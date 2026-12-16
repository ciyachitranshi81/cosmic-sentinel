
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include "rolling_statistics.hpp"

namespace py = pybind11;

PYBIND11_MODULE(cosmic_cpp, module) {
    module.doc() = "COSMIC-Sentinel C++ telemetry engine";

    py::class_<RollingStatistics>(module, "RollingStatistics")
        .def(py::init<std::size_t>())
        .def("add_value", &RollingStatistics::add_value)
        .def("mean", &RollingStatistics::mean)
        .def("standard_deviation", &RollingStatistics::standard_deviation)
        .def("minimum", &RollingStatistics::minimum)
        .def("maximum", &RollingStatistics::maximum)
        .def("get_window", &RollingStatistics::get_window);
}
