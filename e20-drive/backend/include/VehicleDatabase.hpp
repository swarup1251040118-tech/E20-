#pragma once

#include "Vehicle.hpp"
#include <fstream>
#include <sstream>
#include <memory>
#include <exception>


class DataException : public exception {
    string message;
public:
    DataException(const string& m) : message(m) {}
    const char* what() const noexcept override { return message.c_str(); }
};

class VehicleDatabase {
    vector<shared_ptr<Vehicle>> vehicles;  
public:
    void loadFromFile(const string& path) {
        ifstream file(path);                        
        if (!file) throw DataException("Cannot open file: " + path);

        string line;
        getline(file, line);                         
        while (getline(file, line)) {
            if (!line.empty() && line.back() == '\r') line.pop_back();
            if (line.empty()) continue;

            vector<string> cells;                     
            stringstream ss(line);
            string cell;
            while (getline(ss, cell, ',')) cells.push_back(cell);
            if (cells.size() < 15) throw DataException("Bad row in file: " + line);

           
            if (cells[1] == "Bike")         vehicles.push_back(make_shared<Bike>(cells));
            else if (cells[1] == "Scooter") vehicles.push_back(make_shared<Scooter>(cells));
            else if (cells[1] == "Car")     vehicles.push_back(make_shared<Car>(cells));
            else throw DataException("Unknown category: " + cells[1]);
        }
    }
    const vector<shared_ptr<Vehicle>>& all() const { return vehicles; }

    shared_ptr<Vehicle> findById(int id) const {
        for (const auto& v : vehicles)
            if (v->getId() == id) return v;
        throw DataException("Vehicle id not found: " + to_string(id));
    }
};
