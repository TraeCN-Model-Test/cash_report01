#!/bin/bash

# 多维度收支分析功能测试脚本
# 作者: AI Assistant
# 日期: 2025-12-02

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 测试计数器
TEST_COUNT=0
PASS_COUNT=0
FAIL_COUNT=0

# 测试函数
run_test() {
    local test_name="$1"
    local command="$2"
    local expected_exit_code="${3:-0}"
    
    TEST_COUNT=$((TEST_COUNT + 1))
    echo -e "\n${YELLOW}测试 $TEST_COUNT: $test_name${NC}"
    echo "命令: $command"
    
    # 执行命令并捕获输出和退出码
    output=$(eval "$command" 2>&1)
    exit_code=$?
    
    if [ $exit_code -eq $expected_exit_code ]; then
        echo -e "${GREEN}✓ 测试通过${NC}"
        PASS_COUNT=$((PASS_COUNT + 1))
        echo "输出:"
        echo "$output"
        return 0
    else
        echo -e "${RED}✗ 测试失败 (退出码: $exit_code)${NC}"
        FAIL_COUNT=$((FAIL_COUNT + 1))
        echo "输出:"
        echo "$output"
        return 1
    fi
}

# 等待用户确认
wait_confirmation() {
    echo -e "\n${YELLOW}请确认以上测试结果是否正确，按回车键继续...${NC}"
    read -r
}

# 主测试流程
echo -e "${GREEN}=== 多维度收支分析功能测试开始 ===${NC}"

# 测试1: 生成月度报表
echo -e "\n${YELLOW}=== 测试1: 生成月度报表 ===${NC}"
run_test "生成当前月月度报表" "uv run python main.py report monthly"
wait_confirmation

# 测试2: 生成指定月份的月度报表
echo -e "\n${YELLOW}=== 测试2: 生成指定月份的月度报表 ===${NC}"
run_test "生成2023-11月度报表" "uv run python main.py report monthly -m 2023-11"
wait_confirmation

# 测试3: 生成日度报表
echo -e "\n${YELLOW}=== 测试3: 生成日度报表 ===${NC}"
run_test "生成今日日度报表" "uv run python main.py report daily"
wait_confirmation

# 测试4: 生成周度报表
echo -e "\n${YELLOW}=== 测试4: 生成周度报表 ===${NC}"
run_test "生成本周周度报表" "uv run python main.py report weekly"
wait_confirmation

# 测试5: 生成季度报表
echo -e "\n${YELLOW}=== 测试5: 生成季度报表 ===${NC}"
run_test "生成本季度季度报表" "uv run python main.py report quarterly"
wait_confirmation

# 测试6: 生成自定义区间报表
echo -e "\n${YELLOW}=== 测试6: 生成自定义区间报表 ===${NC}"
run_test "生成2023-11-01至2023-11-30的自定义报表" "uv run python main.py report custom -s 2023-11-01 -e 2023-11-30"
wait_confirmation

# 测试7: 生成带环比的月度报表
echo -e "\n${YELLOW}=== 测试7: 生成带环比的月度报表 ===${NC}"
run_test "生成带环比的月度报表" "uv run python main.py report monthly --chain"
wait_confirmation

# 测试8: 生成带分类筛选的报表
echo -e "\n${YELLOW}=== 测试8: 生成带分类筛选的报表 ===${NC}"
run_test "生成带分类筛选的月度报表" "uv run python main.py report monthly --category 工资 --category 餐饮"
wait_confirmation

# 测试9: 生成带自定义字段的报表
echo -e "\n${YELLOW}=== 测试9: 生成带自定义字段的报表 ===${NC}"
run_test "生成带自定义字段的月度报表" "uv run python main.py report monthly --fields amount --fields category --fields date"
wait_confirmation

# 测试10: 生成Markdown格式的报表
echo -e "\n${YELLOW}=== 测试10: 生成Markdown格式的报表 ===${NC}"
run_test "生成Markdown格式的月度报表" "uv run python main.py report monthly --format markdown"
wait_confirmation

# 测试11: 测试无效日期格式
echo -e "\n${YELLOW}=== 测试11: 测试无效日期格式 ===${NC}"
run_test "测试无效日期格式" "uv run python main.py report custom -s 2023-13-01 -e 2023-13-31" 1
wait_confirmation

# 测试12: 测试结束日期早于开始日期
echo -e "\n${YELLOW}=== 测试12: 测试结束日期早于开始日期 ===${NC}"
run_test "测试结束日期早于开始日期" "uv run python main.py report custom -s 2023-12-31 -e 2023-12-01" 1
wait_confirmation

# 测试13: 测试无效分类
echo -e "\n${YELLOW}=== 测试13: 测试无效分类 ===${NC}"
run_test "测试无效分类" "uv run python main.py report monthly --category 不存在的分类"
wait_confirmation

# 测试14: 测试无数据的报表
echo -e "\n${YELLOW}=== 测试14: 测试无数据的报表 ===${NC}"
run_test "测试无数据的报表" "uv run python main.py report monthly -m 2020-01"
wait_confirmation

# 测试15: 测试所有参数组合
echo -e "\n${YELLOW}=== 测试15: 测试所有参数组合 ===${NC}"
run_test "测试所有参数组合" "uv run python main.py report custom -s 2023-11-01 -e 2023-11-30 --chain --category 工资 --category 餐饮 --fields amount --fields category --fields date --format markdown"
wait_confirmation

# 测试总结
echo -e "\n${GREEN}=== 多维度收支分析功能测试完成 ===${NC}"
echo "总测试数: $TEST_COUNT"
echo -e "${GREEN}通过测试数: $PASS_COUNT${NC}"
echo -e "${RED}失败测试数: $FAIL_COUNT${NC}"

if [ $FAIL_COUNT -eq 0 ]; then
    echo -e "${GREEN}✓ 所有测试通过!${NC}"
else
    echo -e "${RED}✗ 有测试失败，请检查以上输出。${NC}"
    exit 1
fi

echo -e "\n${YELLOW}测试脚本执行完毕。${NC}"