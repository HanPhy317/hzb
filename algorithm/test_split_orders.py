
import sys
sys.path.append('d:/pythoncode/hzb/algorithm')
from Reader import read_orders, read_customers, read_distance_matrix
from SeedGen import SeedGenerator

orders_file = 'd:/pythoncode/hzb/dataset/订单信息_补全.xlsx'
user_stats_file = 'd:/pythoncode/hzb/dataset/用户统计结果_带区域标记.csv'
time_window_file = 'd:/pythoncode/hzb/dataset/时间窗.xlsx'
distance_file = 'd:/pythoncode/hzb/dataset/距离矩阵.xlsx'

orders = read_orders(orders_file)
customers = read_customers(orders, user_stats_file, time_window_file)
distance_matrix = read_distance_matrix(distance_file)

seed_gen = SeedGenerator(orders, customers, distance_matrix)

# Let's take customer 44 which has order 942
customer_orders = [942]
from Reader import Route
test_route = Route(vehicle_type=2)
route_capacity = seed_gen._get_route_capacity(test_route)
print(f"route_capacity for type 2: {route_capacity}")
param = 0.8

current_weight = 0.0
current_volume = 0.0
print(f"current_weight = {current_weight}, current_volume={current_volume}")

selected_orders, remaining_orders = seed_gen._split_orders(customer_orders, test_route, current_weight, current_volume)
print(f"selected_orders: {selected_orders}")
print(f"remaining_orders: {remaining_orders}")
order = orders[942]
print(f"order {order.order_id} weight: {order.weight}, volume: {order.volume}")
