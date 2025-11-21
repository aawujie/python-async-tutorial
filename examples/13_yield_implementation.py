"""yield 底层实现原理及 C++ 对比."""

import dis
import inspect
import types


# ============================================================================
# 1. Python yield 的底层实现：状态机
# ============================================================================

def simple_generator():
    """简单的生成器函数."""
    x = 1
    yield x
    x = 2
    yield x
    x = 3
    return x


def demo_python_implementation():
    """演示 Python yield 的底层实现."""
    print("=" * 60)
    print("1. Python yield 的底层实现原理")
    print("=" * 60)

    print("\n【原理】yield 通过状态机实现：")
    print("""
    Python 解释器将生成器函数编译成状态机：
    
    状态 0: 初始状态
        x = 1
        yield x  → 保存状态（x=1, 代码位置=第1个yield）
        返回 1，暂停
    
    状态 1: 从第1个yield恢复
        x = 2
        yield x  → 保存状态（x=2, 代码位置=第2个yield）
        返回 2，暂停
    
    状态 2: 从第2个yield恢复
        x = 3
        return x → 结束，抛出 StopIteration
    """)

    print("\n【字节码】查看编译后的字节码:")
    print("（Python 将函数编译成字节码，yield 变成 YIELD_VALUE 指令）")
    print("\n字节码:")
    dis.dis(simple_generator)

    print("\n【栈帧保存】")
    gen = simple_generator()
    print(f"生成器对象: {gen}")
    print(f"生成器代码对象: {gen.gi_code}")
    print(f"生成器帧对象: {gen.gi_frame}")
    
    print("\n第一次调用 next():")
    value1 = next(gen)
    print(f"  返回值: {value1}")
    print(f"  帧的局部变量: {gen.gi_frame.f_locals}")
    print(f"  帧的代码位置: {gen.gi_frame.f_lasti} (字节码偏移)")
    
    print("\n第二次调用 next():")
    value2 = next(gen)
    print(f"  返回值: {value2}")
    print(f"  帧的局部变量: {gen.gi_frame.f_locals}")
    print(f"  帧的代码位置: {gen.gi_frame.f_lasti}")


# ============================================================================
# 2. 手动实现一个简单的生成器（模拟 yield）
# ============================================================================

class ManualGenerator:
    """手动实现的生成器（模拟 yield 的行为）."""

    def __init__(self):
        self.state = 0  # 状态机状态
        self.x = 0      # 局部变量

    def __iter__(self):
        return self

    def __next__(self):
        """手动实现状态机."""
        if self.state == 0:
            # 初始状态
            self.x = 1
            self.state = 1
            return self.x
        elif self.state == 1:
            # 从第一个 yield 恢复
            self.x = 2
            self.state = 2
            return self.x
        elif self.state == 2:
            # 从第二个 yield 恢复
            self.x = 3
            self.state = 3
            raise StopIteration
        else:
            raise StopIteration


def demo_manual_generator():
    """演示手动实现的生成器."""
    print("\n" + "=" * 60)
    print("2. 手动实现生成器（模拟 yield）")
    print("=" * 60)

    print("\n【手动实现】使用状态机模拟 yield:")
    print("""
    class ManualGenerator:
        def __init__(self):
            self.state = 0  # 状态机状态
            self.x = 0      # 局部变量
        
        def __next__(self):
            if self.state == 0:
                self.x = 1
                self.state = 1
                return self.x
            elif self.state == 1:
                self.x = 2
                self.state = 2
                return self.x
            # ...
    """)

    print("\n使用手动实现的生成器:")
    gen = ManualGenerator()
    for value in gen:
        print(f"  值: {value}")

    print("\n【对比】")
    print("  Python yield: 自动生成状态机代码")
    print("  手动实现: 需要手动管理状态和变量")


# ============================================================================
# 3. C++ 实现方式对比
# ============================================================================

def demo_cpp_comparison():
    """演示 C++ 实现方式."""
    print("\n" + "=" * 60)
    print("3. C++ 实现方式对比")
    print("=" * 60)

    cpp_code = """
    // ============================================================
    // 方式1: C++20 协程（最接近 Python yield）
    // ============================================================
    
    #include <coroutine>
    #include <iostream>
    
    // 生成器类模板
    template<typename T>
    struct Generator {
        struct promise_type {
            T current_value;
            
            auto get_return_object() {
                return Generator{std::coroutine_handle<promise_type>::from_promise(*this)};
            }
            
            auto initial_suspend() { return std::suspend_always{}; }
            auto final_suspend() noexcept { return std::suspend_always{}; }
            
            void unhandled_exception() { std::terminate(); }
            
            auto yield_value(T value) {
                current_value = value;
                return std::suspend_always{};  // 暂停（类似 yield）
            }
        };
        
        std::coroutine_handle<promise_type> coro;
        
        Generator(std::coroutine_handle<promise_type> h) : coro(h) {}
        ~Generator() { if (coro) coro.destroy(); }
        
        // 移动语义
        Generator(const Generator&) = delete;
        Generator& operator=(const Generator&) = delete;
        Generator(Generator&& other) : coro(other.coro) { other.coro = {}; }
        Generator& operator=(Generator&& other) {
            if (this != &other) {
                if (coro) coro.destroy();
                coro = other.coro;
                other.coro = {};
            }
            return *this;
        }
        
        T next() {
            coro.resume();  // 恢复执行（类似 next()）
            return coro.promise().current_value;
        }
        
        bool done() {
            return coro.done();
        }
    };
    
    // 生成器函数（类似 Python 的生成器函数）
    Generator<int> simple_generator() {
        int x = 1;
        co_yield x;  // 类似 Python 的 yield
        x = 2;
        co_yield x;
        x = 3;
        co_return;
    }
    
    int main() {
        auto gen = simple_generator();
        while (!gen.done()) {
            std::cout << gen.next() << std::endl;
        }
        return 0;
    }
    
    // ============================================================
    // 方式2: 传统方式（C++11/14，手动状态机）
    // ============================================================
    
    class ManualGenerator {
    private:
        enum State { START, YIELD1, YIELD2, DONE };
        State state;
        int x;
    
    public:
        ManualGenerator() : state(START), x(0) {}
        
        bool hasNext() {
            return state != DONE;
        }
        
        int next() {
            switch (state) {
                case START:
                    x = 1;
                    state = YIELD1;
                    return x;
                case YIELD1:
                    x = 2;
                    state = YIELD2;
                    return x;
                case YIELD2:
                    x = 3;
                    state = DONE;
                    return x;
                default:
                    throw std::runtime_error("Generator exhausted");
            }
        }
    };
    
    int main() {
        ManualGenerator gen;
        while (gen.hasNext()) {
            std::cout << gen.next() << std::endl;
        }
        return 0;
    }
    """

    print("\n【C++20 协程】最接近 Python yield:")
    print("""
    1. co_yield → 类似 Python 的 yield
    2. 编译器自动生成状态机代码
    3. 协程句柄保存执行状态
    4. coro.resume() → 类似 Python 的 next()
    """)

    print("\n【传统方式（C++11/14）】手动状态机:")
    print("""
    1. 手动定义状态枚举
    2. 手动管理状态转换
    3. 手动保存局部变量
    4. 需要手动实现 next() 逻辑
    """)

    print("\n【关键区别】")
    print("""
    Python:
      - yield 是语言特性，自动处理状态机
      - 解释器自动保存栈帧和局部变量
      - 代码简洁，易读
    
    C++20 协程:
      - co_yield 是语言特性，编译器生成状态机
      - 需要手动定义 promise_type
      - 代码较复杂，但性能好
    
    C++11/14:
      - 完全手动实现状态机
      - 需要手动管理所有状态
      - 代码冗长，容易出错
    """)


# ============================================================================
# 4. 底层实现细节
# ============================================================================

def demo_low_level_details():
    """演示底层实现细节."""
    print("\n" + "=" * 60)
    print("4. 底层实现细节")
    print("=" * 60)

    print("\n【Python yield 的实现机制】")
    print("""
    1. 编译阶段：
       - 函数包含 yield → 标记为生成器函数
       - 编译器生成状态机代码
       - yield 变成 YIELD_VALUE 字节码指令
    
    2. 运行时：
       - 调用生成器函数 → 创建生成器对象
       - 生成器对象包含：
         * gi_code: 代码对象
         * gi_frame: 栈帧对象（保存局部变量和执行位置）
         * gi_running: 是否正在执行
       
    3. next() 调用：
       - 恢复 gi_frame 的执行
       - 执行到 YIELD_VALUE 指令
       - 保存当前状态（局部变量、代码位置）
       - 返回值，暂停执行
       
    4. 状态保存：
       - 所有局部变量保存在 gi_frame.f_locals
       - 代码位置保存在 gi_frame.f_lasti（字节码偏移）
       - 下次调用 next() 时从保存的位置继续
    """)

    print("\n【C++20 协程的实现机制】")
    print("""
    1. 编译阶段：
       - 函数包含 co_yield → 标记为协程
       - 编译器生成状态机代码
       - 创建协程帧（coroutine frame）保存状态
       
    2. 运行时：
       - 调用协程函数 → 创建协程句柄（coroutine handle）
       - 协程句柄包含：
         * promise_type: 协程的 promise 对象
         * 协程帧: 保存局部变量和执行状态
       
    3. resume() 调用：
       - 恢复协程帧的执行
       - 执行到 co_yield
       - 保存当前状态
       - 返回值，暂停执行
       
    4. 状态保存：
       - 局部变量保存在协程帧中
       - 执行位置保存在协程帧中
       - 下次调用 resume() 时从保存的位置继续
    """)


# ============================================================================
# 5. 性能对比
# ============================================================================

def demo_performance_comparison():
    """演示性能对比."""
    print("\n" + "=" * 60)
    print("5. 性能对比")
    print("=" * 60)

    print("\n【内存开销】")
    print("""
    Python yield:
      - 每个生成器对象: ~200-300 字节
      - 栈帧对象: ~500-1000 字节
      - 总计: ~700-1300 字节/生成器
    
    C++20 协程:
      - 协程帧大小取决于局部变量
      - 通常: ~100-500 字节/协程
      - 编译器优化后可能更小
    
    C++11/14 手动实现:
      - 只保存必要的状态变量
      - 通常: ~50-200 字节/生成器
    """)

    print("\n【执行效率】")
    print("""
    Python yield:
      - 解释执行，较慢
      - 但开发效率高，代码简洁
    
    C++20 协程:
      - 编译优化，很快
      - 接近手写代码的性能
    
    C++11/14 手动实现:
      - 最快（无协程开销）
      - 但代码复杂，维护成本高
    """)


# ============================================================================
# 6. 实际示例对比
# ============================================================================

def demo_practical_comparison():
    """实际示例对比."""
    print("\n" + "=" * 60)
    print("6. 实际示例对比：斐波那契数列生成器")
    print("=" * 60)

    print("\n【Python 版本】")
    python_code = """
    def fibonacci(n):
        a, b = 0, 1
        count = 0
        while count < n:
            yield a
            a, b = b, a + b
            count += 1
    
    for value in fibonacci(10):
        print(value)
    """
    print(python_code)

    print("\n【C++20 协程版本】")
    cpp20_code = """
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
    }
    
    auto gen = fibonacci(10);
    while (!gen.done()) {
        std::cout << gen.next() << std::endl;
    }
    """
    print(cpp20_code)

    print("\n【C++11/14 手动实现版本】")
    cpp11_code = """
    class FibonacciGenerator {
    private:
        enum State { START, YIELDING, DONE };
        State state;
        long long a, b;
        int count, max_count;
    
    public:
        FibonacciGenerator(int n) 
            : state(START), a(0), b(1), count(0), max_count(n) {}
        
        bool hasNext() { return state != DONE; }
        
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
    
    FibonacciGenerator gen(10);
    while (gen.hasNext()) {
        std::cout << gen.next() << std::endl;
    }
    """
    print(cpp11_code)

    print("\n【对比总结】")
    print("""
    Python:          3行核心代码，简洁明了
    C++20 协程:      需要定义 Generator 模板（复杂），但使用简单
    C++11/14:        需要手动管理状态（20+ 行代码），容易出错
    """)


async def main():
    """主函数."""
    demo_python_implementation()
    demo_manual_generator()
    demo_cpp_comparison()
    demo_low_level_details()
    demo_performance_comparison()
    demo_practical_comparison()


if __name__ == '__main__':
    import asyncio
    asyncio.run(main())
