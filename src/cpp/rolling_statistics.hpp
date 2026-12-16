
#ifndef ROLLING_STATISTICS_HPP
#define ROLLING_STATISTICS_HPP

#include <cstddef>
#include <vector>

class RollingStatistics {
private:
    std::vector<double> window;
    std::size_t window_size;

public:
    explicit RollingStatistics(std::size_t size);

    void add_value(double value);

    double mean() const;

    double standard_deviation() const;

    double minimum() const;

    double maximum() const;

    std::vector<double> get_window() const;
};

#endif
