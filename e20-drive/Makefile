# Builds the C++ backend. Needs g++ (or clang++) with C++17.
all:
	mkdir -p backend/build
	g++ -std=c++11 -O2 -Ibackend/include backend/src/main.cpp -o backend/build/e20_backend
clean:
	rm -rf backend/build
