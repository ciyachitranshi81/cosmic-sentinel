
#include "rolling_statistics.hpp"

#include <algorithm>
#include <cmath>
#include <stdexcept>

RollingStatistics::RollingStatistics(std::size_t size)
    : window_size(size) {
    if (size == 0) {
        throw std::invalid_argument("Window size must be greater than zero");
    }
}

void RollingStatistics::add_value(double value) {
    window.push_back(value);
    if (window.size() > window_size) {
        window.erase(window.begin());
    }
}

double RollingStatistics::mean() const {
    if (window.empty()) {
        throw std::runtime_error("Window is empty");
    }

    double sum = 0.0;
    for (double value : window) {
        sum += value;
    }

    return sum / window.size();
}

double RollingStatistics::standard_deviation() const {
    if (window.empty()) {
        throw std::runtime_error("Window is empty");
    }

    const double avg = mean();
    double variance = 0.0;
    for (double value : window) {
        variance += (value - avg) * (value - avg);
    }

    variance /= window.size();
    return std::sqrt(variance);
}

double RollingStatistics::minimum() const {
    if (window.empty()) {
        throw std::runtime_error("Window is empty");
    }

    return *std::min_element(window.begin(), window.end());
}

double RollingStatistics::maximum() const {
    if (window.empty()) {
        throw std::runtime_error("Window is empty");
    }

    return *std::max_element(window.begin(), window.end());
}

std::vector<double> RollingStatistics::get_window() const {
    return window;
}
