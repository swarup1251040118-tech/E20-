// E20 Drive - C++ backend.   Usage: e20_backend <command> key=value ...
// Commands: check, cost, xray, maintenance, recommend, compare
#include <iostream>
#include <map>
#include <sstream>
#include "VehicleDatabase.hpp"
#include "E20Checker.hpp"
#include "CostCalculator.hpp"
#include "XRay.hpp"
#include "Maintenance.hpp"
#include "Recommender.hpp"
using namespace std;

int Vehicle::totalVehicles = 0;   // definition of the static member (counts live objects)

// ---- helpers to read "key=value" arguments (STL map) ----
string getText(const map<string, string>& a, const string& key, const string& def = "") {
    auto it = a.find(key);
    return it == a.end() ? def : it->second;
}
double getNum(const map<string, string>& a, const string& key, double def) {
    auto it = a.find(key);
    return (it == a.end() || it->second.empty()) ? def : stod(it->second);
}
// "1:2.5,2:3.1"  ->  map {1: 2.5, 2: 3.1}
map<int, double> parseReductions(const string& text) {
    map<int, double> result;
    stringstream ss(text);
    string pair;
    while (getline(ss, pair, ',')) {
        size_t colon = pair.find(':');
        if (colon != string::npos) result[stoi(pair.substr(0, colon))] = stod(pair.substr(colon + 1));
    }
    return result;
}

int main(int argc, char* argv[]) {
    if (argc < 2) { cout << "{\"error\":\"No command given\"}"; return 1; }
    string command = argv[1];

    map<string, string> args;                     // read key=value pairs
    for (int i = 2; i < argc; i++) {
        string item = argv[i];
        size_t eq = item.find('=');
        if (eq != string::npos) args[item.substr(0, eq)] = item.substr(eq + 1);
    }

    try {                                          // UNIT IV: exception handling
        VehicleDatabase db;
        db.loadFromFile(getText(args, "data", "../data/vehicles.csv"));

        E20Checker checker;
        FuelCostCalculator calculator;
        VehicleXRay xray;
        MaintenanceAdvisor advisor;
        Recommender recommender;

        int year = (int)getNum(args, "year", LATEST_YEAR);

        if (command == "check") {
            shared_ptr<Vehicle> v = db.findById((int)getNum(args, "id", 0));
            E20Result r = checker.check(*v, year);
            ostringstream label;
            label << *v;                           // uses the overloaded << operator
            json::Object o;
            o.add("name", v->getName()).add("category", v->categoryName()).add("year", year)
             .add("status", r.status).add("code", r.code).add("level", r.level)
             .add("summary", r.summary).add("advice", r.advice).add("guideline", v->getGuideline())
             .add("launch_year", v->getLaunchYear()).add("e20_ready_year", v->getE20ReadyYear())
             .add("label", label.str()).add("vehicles_in_database", Vehicle::getTotal());
            cout << o.str();
        }
        else if (command == "cost") {
            shared_ptr<Vehicle> v = db.findById((int)getNum(args, "id", 0));
            double reduction = getNum(args, "reduction", E20Checker::typicalReduction(checker.getCode(*v, year)));
            reduction = clampValue(reduction, 0.0, 30.0);          // function template
            double price = getNum(args, "price", 100);
            CostResult r = calculator.compute(v->getMileage(), reduction, getNum(args, "km_month", 1000),
                                              price, getNum(args, "e20_price", price));
            cout << r.toJson();
        }
        else if (command == "xray") {
            shared_ptr<Vehicle> v = db.findById((int)getNum(args, "id", 0));
            cout << xray.describe(*v, getNum(args, "reduction", 2.0));
        }
        else if (command == "maintenance") {
            shared_ptr<Vehicle> v = db.findById((int)getNum(args, "id", 0));
            cout << advisor.advise(*v, (int)getNum(args, "odo", 0), (int)getNum(args, "last_service", 0),
                                   (int)getNum(args, "months", 0), checker.getCode(*v, year));
        }
        else if (command == "recommend") {
            vector<Evaluation> list = recommender.recommend(db, getText(args, "category", "All"),
                getNum(args, "budget", 100), getNum(args, "km_month", 1000), getNum(args, "price", 100),
                getText(args, "priority", "Balanced"), parseReductions(getText(args, "red")), (size_t)getNum(args, "limit", 8));
            vector<string> items;
            for (const Evaluation& e : list) items.push_back(e.toJson());
            cout << json::array(items);
        }
        else if (command == "compare") {
            map<int, double> reductions = parseReductions(getText(args, "red"));
            vector<string> items;
            stringstream ss(getText(args, "ids"));
            string id;
            while (getline(ss, id, ',')) {
                Evaluation e = recommender.evaluate(db.findById(stoi(id)), getNum(args, "km_month", 1000),
                                                    getNum(args, "price", 100), reductions);
                items.push_back(e.toJson());
            }
            cout << json::array(items);
        }
        else {
            cout << "{\"error\":\"Unknown command: " << command << "\"}";
            return 1;
        }
    }
    catch (const exception& e) {                   // catches DataException and others
        cout << json::Object().add("error", e.what()).str();
        return 1;
    }
    return 0;
}
