#pragma once

#include "Vehicle.hpp"
#include "Utils.hpp"
#include "Json.hpp"
#include <cmath>
using namespace std;

class VehicleXRay {
    int countCylinders(const string& config) const {
        if (contains(config, "single")) return 1;
        if (contains(config, "3-cyl"))  return 3;
        if (contains(config, "4-cyl"))  return 4;
        return 2;
    }
    string coolingText(const string& cooling) const {
        if (contains(cooling, "liquid"))
            return "Coolant circulates through the engine and radiator. Steady temperature, good for big engines and traffic, but heavier.";
        if (contains(cooling, "oil"))
            return "Engine oil also carries heat away from hot spots such as the cylinder head. More stable than fins alone.";
        return "Metal fins on the cylinder shed heat to the passing air. Simple, light and cheap to maintain.";
    }
    string layoutText(int cylinders) const {
        if (cylinders == 1) return "One cylinder: simple, light and strong low-speed torque, with slightly more vibration.";
        if (cylinders == 3) return "Three cylinders: light and efficient, popular in small cars.";
        if (cylinders == 4) return "Four cylinders: smooth, balanced power and refinement.";
        return "Two cylinders: smoother than a single and still compact.";
    }
    string fuelText(const string& fuelSystem) const {
        if (contains(fuelSystem, "carb"))
            return "A carburettor mixes fuel mechanically and cannot adapt to ethanol, so mileage loss can be higher.";
        return "Electronic fuel injection uses sensors and an ECU, so it adapts to ethanol blends well.";
    }
public:
    string describe(const Vehicle& v, double reductionPct) const {
        int cyl = countCylinders(v.getConfiguration());
        double rangeE10 = v.getTankL() * v.getMileage();
        double rangeE20 = rangeE10 * (1 - reductionPct / 100);

        vector<string> facts;
        facts.push_back("Each cylinder displaces about " + to_string((int)round((double)v.getEngineCc() / cyl)) + " cc.");
        facts.push_back("A full tank gives about " + to_string((int)round(rangeE10)) + " km on E10 and " + to_string((int)round(rangeE20)) + " km on E20.");
        facts.push_back("Ethanol holds about 30% less energy per litre than petrol, so mileage dips slightly.");
        facts.push_back("Ethanol absorbs moisture: avoid leaving the vehicle unused for weeks with a part-empty tank.");

        json::Object o;
        o.add("name", v.getName()).add("engine_cc", v.getEngineCc()).add("cylinders", cyl)
         .add("configuration", v.getConfiguration()).add("cooling", v.getCooling())
         .add("tank_l", v.getTankL()).add("fuel_system", v.getFuelSystem())
         .add("range_e10_km", rangeE10).add("range_e20_km", rangeE20)
         .add("cooling_explainer", coolingText(v.getCooling()))
         .add("config_explainer", layoutText(cyl))
         .add("fuel_explainer", fuelText(v.getFuelSystem()))
         .addRaw("did_you_know", json::stringArray(facts));
        return o.str();
    }
};
