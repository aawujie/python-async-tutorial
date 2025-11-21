// C++ 生成器实现示例
// 编译: g++ -std=c++20 cpp_generator_example.cpp -o generator
// 运行: ./generator

#include <iostream>
#include <coroutine>
#include <exception>

// ============================================================================
// C++20 协程实现（推荐方式）
// ============================================================================

template<typename T>
struct Generator {
    struct promise_type {
        T current_value;
        
        // 创建生成器对象
        auto get_return_object() {
            return Generator{std::coroutine_handle<promise_type>::from_promise(*this)};
        }
        
        // 初始挂起点（立即暂停，不执行函数体）
        auto initial_suspend() { 
            return std::suspend_always{}; 
        }
        
        // 最终挂起点（协程结束时暂停）
        auto final_suspend() noexcept { 
            return std::suspend_always{}; 
        }
        
        // 异常处理
        void unhandled_exception() { 
            std::terminate(); 
        }
        
        // co_yield 的实现（类似 Python 的 yield）
        auto yield_value(T value) {
            current_value = value;
            return std::suspend_always{};  // 暂停执行
        }
        
        // co_return 的实现
        void return_void() {}
    };
    
    std::coroutine_handle<promise_type> coro;
    
    Generator(std::coroutine_handle<promise_type> h) : coro(h) {}
    
    ~Generator() { 
        if (coro) coro.destroy(); 
    }
    
    // 禁止拷贝
    Generator(const Generator&) = delete;
    Generator& operator=(const Generator&) = delete;
    
    // 允许移动
    Generator(Generator&& other) noexcept : coro(other.coro) { 
        other.coro = {}; 
    }
    Generator& operator=(Generator&& other) noexcept {
        if (this != &other) {
            if (coro) coro.destroy();
            coro = other.coro;
            other.coro = {};
        }
        return *this;
    }
    
    // 获取下一个值（类似 Python 的 next()）
    T next() {
        coro.resume();  // 恢复执行（从上次暂停的地方继续）
        return coro.promise().current_value;
    }
    
    // 检查是否完成
    bool done() {
        return coro.done();
    }
};

// 生成器函数（类似 Python 的生成器函数）
Generator<int> simple_generator() {
    int x = 1;
    co_yield x;  // 类似 Python 的 yield x
    x = 2;
    co_yield x;
    x = 3;
    co_yield x;
    co_return;   // 结束
}

// 斐波那契数列生成器
Generator<long long> fibonacci(int n) {
    long long a = 0, b = 1;
    int count = 0;
    while (count < n) {
        co_yield a;
        long long temp = a + b;
        a = b;
        b = temp;
        count++;
    }
    co_return;
}

// ============================================================================
// C++11/14 手动实现方式（不推荐，但兼容性好）
// ============================================================================

class ManualFibonacciGenerator {
private:
    enum State { START, YIELDING, DONE };
    State state;
    long long a, b;
    int count, max_count;

public:
    ManualFibonacciGenerator(int n) 
        : state(START), a(0), b(1), count(0), max_count(n) {}
    
    bool hasNext() {
        return state != DONE;
    }
    
    long long next() {
        if (state == START || state == YIELDING) {
            long long result = a;
            long long temp = a + b;
            a = b;
            b = temp;
            count++;
            if (count >= max_count) {
                state = DONE;
            } else {
                state = YIELDING;
            }
            return result;
        }
        throw std::runtime_error("Generator exhausted");
    }
};

// ============================================================================
// 主函数
// ============================================================================

int main() {
    std::cout << "============================================================" << std::endl;
    std::cout << "C++20 协程示例（类似 Python yield）" << std::endl;
    std::cout << "============================================================" << std::endl;
    
    std::cout << "\n1. 简单生成器:" << std::endl;
    auto gen1 = simple_generator();
    while (!gen1.done()) {
        std::cout << "  值: " << gen1.next() << std::endl;
    }
    
    std::cout << "\n2. 斐波那契数列生成器（C++20 协程）:" << std::endl;
    auto fib_gen = fibonacci(10);
    int i = 1;
    while (!fib_gen.done()) {
        std::cout << "  F(" << i++ << ") = " << fib_gen.next() << std::endl;
    }
    
    std::cout << "\n============================================================" << std::endl;
    std::cout << "C++11/14 手动实现示例" << std::endl;
    std::cout << "============================================================" << std::endl;
    
    std::cout << "\n3. 斐波那契数列生成器（手动实现）:" << std::endl;
    ManualFibonacciGenerator manual_fib(10);
    i = 1;
    while (manual_fib.hasNext()) {
        std::cout << "  F(" << i++ << ") = " << manual_fib.next() << std::endl;
    }
    
    std::cout << "\n【对比总结】" << std::endl;
    std::cout << "  C++20 协程: 代码简洁，类似 Python yield" << std::endl;
    std::cout << "  C++11/14:   需要手动管理状态，代码冗长" << std::endl;
    
    return 0;
}
