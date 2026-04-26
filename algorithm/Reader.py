import numpy as np
import pandas as pd

#订单类
class Order:
    def __init__(self, order_id: int, customer_id: int, weight: float, volume: float):
        self.order_id = order_id
        self.customer_id = customer_id
        self.weight = weight
        self.volume = volume

#客户类
class Customer:
    def __init__(self, id: int, 
                 ready_time: float, 
                 due_time: float, 
                 service_time: float = 20.0, 
                 wait_cost_rate: float = 20.0, 
                 penalty_cost_rate: float = 50.0, 
                 in_green_zone: bool = False, 
                 order_ids: list = None):
        self.id = id
        self.ready_time = ready_time
        self.due_time = due_time
        self.service_time = service_time
        self.wait_cost_rate = wait_cost_rate
        self.penalty_cost_rate = penalty_cost_rate
        self.in_green_zone = in_green_zone
        self.order_ids = order_ids or []
        self.total_weight = 0.0
        self.total_volume = 0.0
    
    def calculate_totals(self, orders):
        self.total_weight = sum(orders[order_id].weight for order_id in self.order_ids if order_id in orders)
        self.total_volume = sum(orders[order_id].volume for order_id in self.order_ids if order_id in orders)

#站点类
class Stop:
    def __init__(self, customer_id: int, 
                 picked_order_ids: list = None, 
                 arrival_time: float = 0.0, 
                 start_service_time: float = 0.0, 
                 departure_time: float = 0.0, 
                 cumulative_weight: float = 0.0, 
                 cumulative_volume: float = 0.0):
        self.customer_id = customer_id
        self.picked_order_ids = picked_order_ids or []
        self.arrival_time = arrival_time
        self.start_service_time = start_service_time
        self.departure_time = departure_time
        self.cumulative_weight = cumulative_weight
        self.cumulative_volume = cumulative_volume
        self.v = get_speed_at_time(self.departure_time)

    def __str__(self):
        return f"Stop(customer_id={self.customer_id}, picked_order_ids={self.picked_order_ids}, " \
               f"arrival_time={self.arrival_time}, start_service_time={self.start_service_time}, " \
               f"departure_time={self.departure_time}, cumulative_weight={self.cumulative_weight}, " \
               f"cumulative_volume={self.cumulative_volume})"
    def calculate_user_cost(self, customers):
        if self.arrival_time > customers[self.customer_id].due_time:
            #向上取整
            return customers[self.customer_id].penalty_cost_rate * np.ceil(self.arrival_time - customers[self.customer_id].due_time)
        elif self.arrival_time < customers[self.customer_id].ready_time:
            return customers[self.customer_id].wait_cost_rate * np.ceil(customers[self.customer_id].ready_time - self.arrival_time)
        else:
            return 0.0
        
    
    def __repr__(self):
        return self.__str__()

#路线类
class Route:
    def __init__(self, vehicle_type: int, 
                 stops: list = None, 
                 total_distance: float = 0.0, 
                 total_energy_cons: float = 0.0, 
                 total_carbon: float = 0.0, 
                 total_penalty: float = 0.0):
        self.vehicle_type = vehicle_type
        self.stops = stops or []
        self.total_distance = total_distance
        self.total_energy_cons = total_energy_cons
        self.total_carbon = total_carbon
        self.total_penalty = total_penalty
    
    def __str__(self):
        return f"Route(vehicle_type={self.vehicle_type}, stops_count={len(self.stops)}, " \
               f"total_distance={self.total_distance}, total_energy_cons={self.total_energy_cons}, " \
               f"total_carbon={self.total_carbon}, total_penalty={self.total_penalty})"
    
    def __repr__(self):
        return self.__str__()

#解决方案类
class Solution:
    def __init__(self, routes: list = None, 
                 unassigned_orders: list = None, 
                 total_cost: float = 0.0, 
                 vehicle_usage: dict = None):
        self.routes = routes or []
        self.unassigned_orders = unassigned_orders or []
        self.total_cost = total_cost
        self.vehicle_usage = vehicle_usage or {}
    
    def __str__(self):
        return f"Solution(routes_count={len(self.routes)}, unassigned_orders_count={len(self.unassigned_orders)}, " \
               f"total_cost={self.total_cost}, vehicle_usage={self.vehicle_usage})"
    
    def __repr__(self):
        return self.__str__()

#读取订单信息
def read_orders(file_path):
    try:
        df = pd.read_excel(file_path)
        
        orders = {}
        for _, row in df.iterrows():
            order_id = int(row['订单编号'])
            customer_id = int(row['目标客户编号'])
            weight = float(row['重量'])
            volume = float(row['体积'])
            
            order = Order(order_id, customer_id, weight, volume)
            orders[order_id] = order
        
        print(f"\n成功读取 {len(orders)} 个订单")
        return orders
    except Exception as e:
        print(f"读取文件失败: {e}")
        return {}

#读取用户字典
def read_customers(orders, user_stats_file, time_window_file):
    try:
        # 1. 读取用户统计结果_带区域标记
        user_df = pd.read_csv(user_stats_file)
        
        # 2. 读取时间窗
        time_df = pd.read_excel(time_window_file)
        
        # 3. 收集每个客户的订单ID
        customer_orders = {}
        for order_id, order in orders.items():
            customer_id = order.customer_id
            if customer_id not in customer_orders:
                customer_orders[customer_id] = []
            customer_orders[customer_id].append(order_id)
        
        # 4. 创建客户字典
        customers = {}
        for _, row in user_df.iterrows():
            customer_id = int(row['客户ID'])
            in_green_zone = bool(row['是否在区内'])
            
            # 查找时间窗
            time_row = time_df[time_df['客户编号'] == customer_id]
            if not time_row.empty:
                start_time_str = time_row['开始时间'].iloc[0]
                end_time_str = time_row['结束时间'].iloc[0]
                
                # 转换时间为小时
                start_hour = int(start_time_str.split(':')[0]) + int(start_time_str.split(':')[1]) / 60
                end_hour = int(end_time_str.split(':')[0]) + int(end_time_str.split(':')[1]) / 60
            else:
                # 如果没有时间窗，设置默认值
                start_hour = 8.0  # 8:00
                end_hour = 20.0  # 20:00
            
            # 获取该客户的订单ID列表
            order_ids = customer_orders.get(customer_id, [])
            
            # 创建客户实例
            customer = Customer(
                id=customer_id,
                ready_time=start_hour,
                due_time=end_hour,
                in_green_zone=in_green_zone,
                order_ids=order_ids
            )
            
            # 计算总重量和总体积
            customer.calculate_totals(orders)
            
            customers[customer_id] = customer
        
        print(f"\n成功读取 {len(customers)} 个客户")
        return customers
    except Exception as e:
        print(f"读取客户信息失败: {e}")
        return {}

#距离矩阵读取函数，返回距离矩阵（numpy数组）
def read_distance_matrix(file_path):
    try:
        df = pd.read_excel(file_path)
        
        # 检查是否有索引列
        if df.columns[0] == 'Unnamed: 0' or df.columns[0].startswith('客户'):
            # 移除索引列，只保留数值部分
            distance_matrix = df.iloc[:, 1:].values
        else:
            distance_matrix = df.values
        
        distance_matrix = np.array(distance_matrix, dtype=float)
        
        return distance_matrix
    except Exception as e:
        print(f"读取距离矩阵失败: {e}")
        return np.array([])

#速度函数，根据时间返回速度（km/h）
def get_speed_at_time(time_hours):
    # 定义时间区间（小时）
    # 8:00 = 8小时, 9:00 = 9小时, 10:00 = 10小时, 11:30 = 11.5小时, 13:00 = 13小时, 15:00 = 15小时, 17:00 = 17小时
    
    # 拥堵时段：8:00–9:00 与 11:30–13:00
    if (8 <= time_hours < 9) or (11.5 <= time_hours < 13):
        return 9.8
    # 一般时段：10:00–11:30 与 15:00–17:00
    elif (10 <= time_hours < 11.5) or (15 <= time_hours < 17):
        return 35.4
    # 顺畅时段：9:00–10:00 与 13:00–15:00
    elif (9 <= time_hours < 10) or (13 <= time_hours < 15):
        return 55.3
    # 其他时段默认顺畅
    else:
        return 55.3

# 二次函数定义
def quadratic_function(x, a, b, c):
    return a * x**2 + b * x + c

# 百公里油耗计算函数


def calculate_fuel_consumption(v):
    """
    计算百公里油耗（升/百公里）
    :param v: 速度（km/h）
    :return: 百公里油耗
    """
    return quadratic_function(v, a=0.0025, b=-0.2554, c=31.75)

# 百公里电耗计算函数
def calculate_electricity_consumption(v):
    """
    计算百公里电耗（kWh/百公里）
    :param v: 速度（km/h）
    :return: 百公里电耗
    """
    return quadratic_function(v, a=0.0014, b=-0.12, c=36.19)

#返回油价（元/升）或者是电费（元/kWh） 以及 碳排放转换系数
def Price(vehicle_type : int):
    if vehicle_type == 1 or vehicle_type == 3 or vehicle_type == 4:
        return 7.61,2.547,0.4
    elif vehicle_type == 2 or vehicle_type == 5:
        return 1.64,0.501,0.35
    else:
        return 0, 0, 0
    
if __name__ == "__main__":
    file_path = r'd:/pythoncode/hzb/dataset/订单信息_补全.xlsx'
    orders = read_orders(file_path)
    print(orders)
    print("\n")

    distance_file = r'd:/pythoncode/hzb/dataset/距离矩阵.xlsx'
    distance_matrix = read_distance_matrix(distance_file)
    print("\n距离矩阵示例:")
    print(distance_matrix[:5, :5])
    
    # 测试读取用户字典
    user_stats_file = r'd:/pythoncode/hzb/dataset/用户统计结果_带区域标记.csv'
    time_window_file = r'd:/pythoncode/hzb/dataset/时间窗.xlsx'
    customers = read_customers(orders, user_stats_file, time_window_file)
    print("\n测试读取用户字典:")
    print(f"客户数量: {len(customers)}")
    # 打印前5个客户信息
    total_count = 0
    for i, (customer_id, customer) in enumerate(list(customers.items())):
        print(f"客户 {customer_id}: ready_time={customer.ready_time:.2f}, due_time={customer.due_time:.2f}, " \
              f"in_green_zone={customer.in_green_zone}, order_count={len(customer.order_ids)}, " \
              f"total_weight={customer.total_weight:.2f}, total_volume={customer.total_volume:.2f}")
        total_count += len(customer.order_ids)
    print(f"总订单数: {total_count}")