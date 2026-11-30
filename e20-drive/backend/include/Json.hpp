#pragma once

#include <string>
#include <vector>
#include <sstream>
#include <iomanip>

namespace json {

inline std::string esc(const std::string& s) {
    std::string o;
    for (char c : s) {
        switch (c) {
            case '"':  o += "\\\""; break;
            case '\\': o += "\\\\"; break;
            case '\n': o += "\\n";  break;
            case '\r': break;
            default:   o += c;
        }
    }
    return o;
}

class Object {
    std::vector<std::string> parts_;
public:
    Object& add(const std::string& k, const std::string& v) { parts_.push_back("\"" + esc(k) + "\":\"" + esc(v) + "\""); return *this; }
    Object& add(const std::string& k, const char* v)        { return add(k, std::string(v)); }
    Object& add(const std::string& k, double v) {
        std::ostringstream ss; ss << std::fixed << std::setprecision(2) << v;
        parts_.push_back("\"" + esc(k) + "\":" + ss.str()); return *this;
    }
    Object& add(const std::string& k, int v)  { parts_.push_back("\"" + esc(k) + "\":" + std::to_string(v)); return *this; }
    Object& add(const std::string& k, bool v) { parts_.push_back("\"" + esc(k) + "\":" + (v ? "true" : "false")); return *this; }
    Object& addRaw(const std::string& k, const std::string& raw) { parts_.push_back("\"" + esc(k) + "\":" + raw); return *this; }
    std::string str() const {
        std::string o = "{";
        for (size_t i = 0; i < parts_.size(); ++i) { if (i) o += ","; o += parts_[i]; }
        return o + "}";
    }
};

inline std::string array(const std::vector<std::string>& items) {
    std::string o = "[";
    for (size_t i = 0; i < items.size(); ++i) { if (i) o += ","; o += items[i]; }
    return o + "]";
}
inline std::string stringArray(const std::vector<std::string>& items) {
    std::vector<std::string> q;
    for (auto& s : items) q.push_back("\"" + esc(s) + "\"");
    return array(q);
}

} // namespace json
