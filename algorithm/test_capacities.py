
import sys
sys.path.append('d:/pythoncode/hzb/algorithm')
from SeedGen import SeedGenerator
from Reader import read_orders, read_customers, read_distance_matrix

orders_file = 'd:/pythoncode/hzb/dataset/订单信息_补全.xlsx'
user_stats_file = 'd:/pythoncode/hzb/dataset/用户统计结果_带区域标记.csv'
time_window_file = 'd:/pythoncode/hzb/dataset/时间窗.xlsx'
distance_file = 'd:/pythoncode/hzb/dataset/距离矩阵.xlsx'

orders = read_orders(orders_file)
customers = read_customers(orders, user_stats_file, time_window_file)
distance_matrix = read_distance_matrix(distance_file)

seed_gen = SeedGenerator(orders, customers, distance_matrix)

for i in range(1,6):
    cap = seed_gen._get_route_capacity(type('DummyRoute', (object,), {'vehicle_type':i})())
    print(f"type {i} capacity: {cap}, *0.8: {cap['weight']*0.8:.2f}, {cap['volume']*0.8:.2f}")

order_942 = orders[942]
print(f"\norder 942 weight: {order_942.weight:.2f}")

order_281 = orders[281]
print(f"order 281 weight: {order_281.weight:.2f}")

order_36 = orders[36]
print(f"order 36 weight: {order_36.weight:.2f}")
