#pragma once

#include "Json.hpp"
using namespace std;

struct CostResult {
    double mileageE10, mileageE20, reductionPct;
    double monthE10, monthE20, yearE10, yearE20, extraMonth, extraYear;

    string toJson() const {
        json::Object o;
        o.add("mileage_e10", mileageE10).add("mileage_e20", mileageE20).add("reduction_pct", reductionPct)
         .add("cost_month_e10", monthE10).add("cost_month_e20", monthE20)
         .add("cost_year_e10", yearE10).add("cost_year_e20", yearE20)
         .add("extra_month", extraMonth).add("extra_year", extraYear);
        return o.str();
    }
};

class FuelCostCalculator {
public:
    CostResult compute(double mileage, double reductionPct, double kmPerMonth,
                       double priceE10, double priceE20) const {
        CostResult r;
        r.mileageE10 = mileage;
        r.reductionPct = reductionPct;
        r.mileageE20 = mileage * (1 - reductionPct / 100);          
        r.monthE10 = kmPerMonth / r.mileageE10 * priceE10;           
        r.monthE20 = kmPerMonth / r.mileageE20 * priceE20;
        r.yearE10 = r.monthE10 * 12;
        r.yearE20 = r.monthE20 * 12;
        r.extraMonth = r.monthE20 - r.monthE10;
        r.extraYear = r.yearE20 - r.yearE10;
        return r;
    }
};
