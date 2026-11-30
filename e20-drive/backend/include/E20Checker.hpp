#pragma once
#include "Vehicle.hpp"
#include <string>
using namespace std;

const int LATEST_YEAR = 2026;
const int BS6_YEAR = 2020;

struct E20Result {
    int code;                    
    string status, level, summary, advice;
};

class E20Checker {
public:
    int getCode(const Vehicle& v, int year) const {
        if (year < v.getLaunchYear())  return -1;   // model not made that year
        if (year >= v.getE20ReadyYear()) return 0;  // built for E20
        if (year >= BS6_YEAR)          return 1;    // BS6, rated E10
        return 2;                                   // older vehicle
    }
    static string statusName(int code) {
        if (code == 0) return "Compatible";
        if (code == 1) return "Partially Compatible";
        if (code == 2) return "Not Recommended";
        return "Not Applicable";
    }
   
    static double typicalReduction(int code) {
        if (code == 1) return 4.5;
        if (code == 2) return 7.5;
        return 1.5;
    }

    
    E20Result check(const Vehicle& v, int year) const {
        E20Result r;
        r.code = getCode(v, year);
        r.status = statusName(r.code);
        string name = to_string(year) + " " + v.getName();

        if (r.code == 0) {
            r.level = "ok";
            r.summary = "The " + name + " is designed for E20 petrol (up to 20% ethanol).";
            r.advice = "You can fill E20 with confidence. Expect a small mileage change.";
        } else if (r.code == 1) {
            r.level = "warn";
            r.summary = "The " + name + " is a BS6-era model rated for E10. E20 usually works but is not factory-certified.";
            r.advice = "Occasional E20 is generally fine. Get fuel hoses, seals and the fuel filter inspected.";
        } else if (r.code == 2) {
            r.level = "bad";
            r.summary = "The " + name + " pre-dates BS6 and was not built for high ethanol blends.";
            r.advice = "Prefer E10 or ethanol-free petrol. If you use E20, replace rubber fuel lines and watch for rough idle.";
        } else {
            r.level = "info";
            r.summary = "The " + v.getName() + " was launched in " + to_string(v.getLaunchYear()) + ", so there is no " + to_string(year) + " model.";
            r.advice = "Choose a model year from " + to_string(v.getLaunchYear()) + " onwards.";
        }
        return r;
    }
    E20Result check(const Vehicle& v) const { return check(v, LATEST_YEAR); }
};
