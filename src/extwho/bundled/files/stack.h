#pragma once
#include <vector>

namespace tools {
template <typename T>
class Stack {
public:
    void push(const T& value) { items.push_back(value); }
    bool empty() const { return items.empty(); }
private:
    std::vector<T> items;
};
}
