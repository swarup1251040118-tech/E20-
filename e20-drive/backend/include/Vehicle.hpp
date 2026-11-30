#pragma once

#include <string>
#include <vector>
#include <iostream>
using namespace std;

struct ServiceTask {         
    string name;
    int everyKm;              
    int everyMonths;          
    string note;
};


class Vehicle {
private:                                  
    int id;
    string brand, model;
    int launchYear, e20ReadyYear;
    double mileage, priceLakh;
    int engineCc;
    string configuration, cooling;
    double tankL;
    string fuelSystem, guideline;
    double maintCost;                     
    static int totalVehicles;             
                                          

public:
   
    Vehicle(const vector<string>& c) {
        this->id = stoi(c[0]);
        this->brand = c[2];            this->model = c[3];
        this->launchYear = stoi(c[4]); this->e20ReadyYear = stoi(c[5]);
        this->mileage = stod(c[6]);    this->priceLakh = stod(c[7]);
        this->engineCc = stoi(c[8]);   this->configuration = c[9];
        this->cooling = c[10];         this->tankL = stod(c[11]);
        this->fuelSystem = c[12];      this->guideline = c[13];
        this->maintCost = stod(c[14]);
        totalVehicles++;
    }
    
    virtual ~Vehicle() { totalVehicles--; }

    
    int getId() const { return id; }
    string getBrand() const { return brand; }
    string getModel() const { return model; }
    string getName() const { return brand + " " + model; }
    int getLaunchYear() const { return launchYear; }
    int getE20ReadyYear() const { return e20ReadyYear; }
    double getMileage() const { return mileage; }
    double getPriceLakh() const { return priceLakh; }
    int getEngineCc() const { return engineCc; }
    string getConfiguration() const { return configuration; }
    string getCooling() const { return cooling; }
    double getTankL() const { return tankL; }
    string getFuelSystem() const { return fuelSystem; }
    string getGuideline() const { return guideline; }
    double getMaintCost() const { return maintCost; }
    static int getTotal() { return totalVehicles; }

    
    virtual string categoryName() const = 0;
    virtual vector<ServiceTask> serviceTasks() const = 0;

    
    bool operator<(const Vehicle& other) const { return priceLakh < other.priceLakh; }

    
    friend ostream& operator<<(ostream& os, const Vehicle& v) {
        os << v.brand << " " << v.model << " | " << v.engineCc << " cc | Rs "
           << v.priceLakh << " lakh";
        return os;
    }
};

// ------------------------- Derived classes -------------------------------
class Bike : public Vehicle {
public:
    Bike(const vector<string>& c) : Vehicle(c) {}
    string categoryName() const override { return "Bike"; }
    vector<ServiceTask> serviceTasks() const override {
        return {
            {"Engine oil change", 4000, 6, "Use the grade given in the owner manual."},
            {"Chain clean & lubrication", 600, 0, "Keeps the chain quiet and long-lasting."},
            {"Air filter clean / replace", 6000, 12, "A clogged filter reduces mileage."},
            {"Spark plug check / replace", 8000, 12, "Worn plugs cause hard starting."},
            {"Brake pads & fluid inspection", 6000, 12, "Check pad thickness and fluid level."},
            {"Fuel line, hose & filter check (E20)", 10000, 12, "Ethanol can age old rubber parts faster."}
        };
    }
};

class Scooter : public Vehicle {
public:
    Scooter(const vector<string>& c) : Vehicle(c) {}
    string categoryName() const override { return "Scooter"; }
    vector<ServiceTask> serviceTasks() const override {
        return {
            {"Engine oil change", 3000, 6, "Scooters run hot in traffic."},
            {"Gear / transmission oil", 10000, 12, "Check level and replace when due."},
            {"Air filter clean / replace", 6000, 12, "Clean earlier on dusty roads."},
            {"Spark plug check / replace", 8000, 12, "Replace if worn or fouled."},
            {"CVT belt & roller inspection", 15000, 24, "Worn belts cause jerks."},
            {"Fuel line, hose & filter check (E20)", 10000, 12, "Ethanol can age old rubber parts faster."}
        };
    }
};

class Car : public Vehicle {
public:
    Car(const vector<string>& c) : Vehicle(c) {}
    string categoryName() const override { return "Car"; }
    vector<ServiceTask> serviceTasks() const override {
        return {
            {"Engine oil & oil filter", 10000, 12, "Whichever comes first: km or months."},
            {"Air filter replace", 15000, 12, "Replace sooner in dusty areas."},
            {"Tyre rotation & alignment", 10000, 6, "Even wear and better mileage."},
            {"Brake pads & discs inspection", 20000, 12, "Check pads, discs and brake fluid."},
            {"Fuel filter & fuel hose check (E20)", 20000, 24, "Ethanol can age old rubber parts faster."},
            {"Spark plugs replace", 30000, 36, "Worn plugs waste fuel."},
            {"Coolant flush", 40000, 24, "Prevents overheating."}
        };
    }
};
