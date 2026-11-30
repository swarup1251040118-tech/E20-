#pragma once

#include "Vehicle.hpp"
#include "Json.hpp"
using namespace std;

class MaintenanceAdvisor {
public:
    string advise(const Vehicle& v, int odometer, int lastServiceKm, int monthsSince, int e20Code) const {
        int kmSince = odometer - lastServiceKm;
        if (kmSince < 0) kmSince = 0;

        vector<string> overdue, dueSoon, ok;        
        for (const ServiceTask& t : v.serviceTasks()) {  
            int remaining = t.everyKm - kmSince;
            bool hasMonths = t.everyMonths > 0;

            string status;
            if (remaining <= 0 || (hasMonths && monthsSince >= t.everyMonths)) status = "Overdue";
            else if (remaining <= 0.15 * t.everyKm || (hasMonths && monthsSince >= 0.85 * t.everyMonths)) status = "Due Soon";
            else status = "OK";

            json::Object o;
            o.add("task", t.name).add("status", status).add("note", t.note)
             .add("next_due_km", lastServiceKm + t.everyKm).add("interval_months", t.everyMonths);

            if (status == "Overdue") overdue.push_back(o.str());
            else if (status == "Due Soon") dueSoon.push_back(o.str());
            else ok.push_back(o.str());
        }
        vector<string> items = overdue;             // most urgent first
        items.insert(items.end(), dueSoon.begin(), dueSoon.end());
        items.insert(items.end(), ok.begin(), ok.end());

        vector<string> tips;
        tips.push_back("Buy fuel from busy stations so the ethanol blend stays fresh.");
        tips.push_back("Avoid running the tank near-empty; water and sediment settle at the bottom.");
        if (e20Code == 1 || e20Code == 2)
            tips.push_back("This model year is not factory-certified for E20: inspect rubber fuel hoses and gaskets at every service.");

        json::Object out;
        out.add("km_since_service", kmSince)
           .add("overdue_count", (int)overdue.size()).add("due_soon_count", (int)dueSoon.size())
           .addRaw("items", json::array(items)).addRaw("e20_tips", json::stringArray(tips));
        return out.str();
    }
};
