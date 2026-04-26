
import sys
sys.path.append('d:/pythoncode/hzb/algorithm')
from Reader import read_orders, read_customers, read_distance_matrix
from SeedGen import SeedGenerator

# 读取数据
orders_file = 'd:/pythoncode/hzb/dataset/订单信息_补全_清洗.xlsx'
user_stats_file = 'd:/pythoncode/hzb/dataset/用户统计结果_带区域标记.csv'
time_window_file = 'd:/pythoncode/hzb/dataset/时间窗.xlsx'
distance_file = 'd:/pythoncode/hzb/dataset/距离矩阵.xlsx'

orders = read_orders(orders_file)
customers = read_customers(orders, user_stats_file, time_window_file)
distance_matrix = read_distance_matrix(distance_file)

# 测试种子生成器
print("Testing SeedGenerator...")
seed_gen = SeedGenerator(orders, customers, distance_matrix)
initial_solution = seed_gen.random_initial_seed()

print("Initial solution created!")
print(initial_solution)
