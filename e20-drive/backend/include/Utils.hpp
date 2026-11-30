#pragma once
// Small helper functions used by several classes.
#include <string>
using namespace std;

inline string toLower(string s) {
    for (char& c : s) c = (char)tolower(c);
    return s;
}
// true if "text" contains "word" (ignores upper/lower case)
inline bool contains(const string& text, const string& word) {
    return toLower(text).find(toLower(word)) != string::npos;
}
// UNIT III - Function template: works for int, double, ...
template <typename T>
T clampValue(T value, T low, T high) {
    if (value < low)  return low;
    if (value > high) return high;
    return value;
}
