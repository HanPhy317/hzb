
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

# 开始调试
vehicle_usage = seed_gen.calculate_vehicle_base()
print(f"vehicle_usage: {vehicle_usage}")

customer_orders = seed_gen._collect_customer_orders()
customer_orders_copy = {k: v.copy() for k, v in customer_orders.items()}

routes = []
for vehicle_type, count in vehicle_usage.items():
    for _ in range(count):
        route = seed_gen.vehicle_mapping.get(vehicle_type, 'unknown')
        routes.append(seed_gen.vehicle_mapping.get(vehicle_type))

# Wait, let's call random_initial_seed step by step!
pending_orders = [(cid, orders.copy()) for cid, orders in customer_orders_copy.items()]
print(f"Initial pending_orders count: {len(pending_orders)}")
import random
random.shuffle(pending_orders)

# Let's look at what's in pending_orders!
for i in range(min(5, len(pending_orders))):
    print(f"pending_orders[{i}]: {pending_orders[i]}")

# Let's test _can_add_more_to_route!
routes_test = []
for vehicle_type, count in vehicle_usage.items():
    for _ in range(count):
        from Reader import Route
        routes_test.append(Route(vehicle_type=vehicle_type))

print("Testing available routes first iteration:")
available_routes = [route for route in routes_test if seed_gen._can_add_more_to_route(route, customer_orders_copy)]
print(f"available_routes: {len(available_routes)}")
for route in available_routes[:5]:
    print(f"  route: {route}")
