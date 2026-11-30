#pragma once

#include "VehicleDatabase.hpp"
#include "E20Checker.hpp"
#include "CostCalculator.hpp"
#include <map>
#include <algorithm>
using namespace std;

struct Evaluation {
    shared_ptr<Vehicle> vehicle;
    int e20Code;
    double reduction, mileageE20, yearlyFuel, yearlyMaint, yearlyTotal, fiveYearCost, score;

    string toJson() const {
        json::Object o;
        o.add("id", vehicle->getId()).add("name", vehicle->getName()).add("category", vehicle->categoryName())
         .add("price_lakh", vehicle->getPriceLakh()).add("e20_status", E20Checker::statusName(e20Code))
         .add("e20_code", e20Code).add("mileage_e10", vehicle->getMileage()).add("mileage_e20", mileageE20)
         .add("reduction_pct", reduction).add("yearly_fuel", yearlyFuel).add("yearly_maint", yearlyMaint)
         .add("yearly_total", yearlyTotal).add("five_year_cost", fiveYearCost).add("score", score);
        return o.str();
    }
};

inline bool higherScore(const Evaluation& a, const Evaluation& b) { return a.score > b.score; }

class Recommender {
    E20Checker checker;
    FuelCostCalculator calculator;
public:
    
    Evaluation evaluate(shared_ptr<Vehicle> v, double kmPerMonth, double price, const map<int, double>& reductions) const {
        Evaluation e;
        e.vehicle = v;
        e.e20Code = checker.getCode(*v, LATEST_YEAR);
        auto found = reductions.find(v->getId());                    // ML value (map lookup)
        e.reduction = (found != reductions.end()) ? found->second : E20Checker::typicalReduction(max(0, e.e20Code));
        CostResult c = calculator.compute(v->getMileage(), e.reduction, kmPerMonth, price, price);
        e.mileageE20 = c.mileageE20;
        e.yearlyFuel = c.yearE20;
        e.yearlyMaint = v->getMaintCost();
        e.yearlyTotal = e.yearlyFuel + e.yearlyMaint;
        e.fiveYearCost = v->getPriceLakh() * 100000 + 5 * e.yearlyTotal;
        e.score = 0;
        return e;
    }

    vector<Evaluation> recommend(const VehicleDatabase& db, const string& category, double budgetLakh,
                                 double kmPerMonth, double price, const string& priority,
                                 const map<int, double>& reductions, size_t limit) const {
        vector<Evaluation> list;
        for (const auto& v : db.all()) {
            if (category != "All" && v->categoryName() != category) continue;   // category filter
            if (v->getPriceLakh() > budgetLakh) continue;                       // budget filter
            list.push_back(evaluate(v, kmPerMonth, price, reductions));
        }
        if (list.empty()) return list;

        
        double bestMileage = 0, lowestCost = 1e18, lowestMaint = 1e18;
        for (const Evaluation& e : list) {
            bestMileage = max(bestMileage, e.mileageE20);
            lowestCost = min(lowestCost, e.yearlyTotal);
            lowestMaint = min(lowestMaint, e.yearlyMaint);
        }

        
        double wMileage = 0.30, wCost = 0.30, wE20 = 0.20, wMaint = 0.20;       // Balanced
        if (priority == "Best mileage")             { wMileage = 0.50; wCost = 0.20; wE20 = 0.15; wMaint = 0.15; }
        if (priority == "Lowest running cost")      { wMileage = 0.10; wCost = 0.50; wE20 = 0.10; wMaint = 0.30; }
        if (priority == "E20 safety")               { wMileage = 0.15; wCost = 0.15; wE20 = 0.55; wMaint = 0.15; }

        for (Evaluation& e : list) {
            double e20Score = (e.e20Code == 0) ? 1.0 : (e.e20Code == 1 ? 0.5 : 0.1);
            e.score = 100 * (wMileage * e.mileageE20 / bestMileage + wCost * lowestCost / e.yearlyTotal
                             + wE20 * e20Score + wMaint * lowestMaint / e.yearlyMaint);
        }
        sort(list.begin(), list.end(), higherScore);       // best first
        if (list.size() > limit) list.resize(limit);
        return list;
    }
};
