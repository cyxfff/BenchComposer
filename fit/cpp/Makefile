CXX := g++
CXXFLAGS := -O3 -std=gnu++20 -fopenmp
LDFLAGS := -lm

ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
SRC_DIR := $(ROOT)/src
INC_DIR := $(ROOT)/include
BIN_DIR := $(ROOT)/bin
TARGET := $(BIN_DIR)/raw_count_solver
SOURCES := $(sort $(wildcard $(SRC_DIR)/*.cpp))

.PHONY: all clean

all: $(TARGET)

$(TARGET): $(SOURCES)
	mkdir -p $(BIN_DIR)
	$(CXX) $(CXXFLAGS) -I$(INC_DIR) $^ -o $@ $(LDFLAGS)

clean:
	rm -f $(TARGET)
