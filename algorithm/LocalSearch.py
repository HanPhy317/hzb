import random
import numpy as np
from Reader import Order, Customer, Stop, Route, Solution, get_speed_at_time, calculate_fuel_consumption, calculate_electricity_consumption, Price

class LocalSearch:
    def __init__(self, orders, customers, distance_matrix):
        self.orders = orders
        self.customers = customers
        self.distance_matrix = distance_matrix
        self.vehicle_mapping = {
            1: 'Pcar3',  # 小型油车
            2: 'Ecar2',  # 小型电车
            3: 'Pcar2',  # 中型油车
            4: 'Pcar1',  # 大型油车
            5: 'Ecar1'   # 大型电车
        }
        self.vehicle_capacities = {
            'Pcar1': {'Q': 3000, 'U': 13.5, 'N': 60},
            'Pcar2': {'Q': 1500, 'U': 10.8, 'N': 50},
            'Pcar3': {'Q': 1250, 'U': 6.5, 'N': 50},
            'Ecar1': {'Q': 3000, 'U': 15, 'N': 10},
            'Ecar2': {'Q': 1250, 'U': 8.5, 'N': 15}
        }
        self.param = 0.8  # 预留参数，用于调整容量检查的严格程度
    
    def local_search(self, solution, max_iterations=100):
        """执行局部搜索"""
        current_solution = solution
        current_cost = solution.total_cost
        
        for _ in range(max_iterations):
            # 随机选择一种邻域操作
            neighborhood_operation = random.choice([
                self._swap_customers,
                self._insert_customer,
                self._remove_and_reinsert,
                self._2_opt,
                self._change_vehicle_type,
                self._swap_vehicle_assignments,
                self._split_route,
                self._merge_routes,
                self._reorder_customers,
                self._adjust_service_times
            ])
            
            # 执行邻域操作
            new_solution = neighborhood_operation(current_solution)
            
            # 计算新解的成本
            new_cost = self._calculate_solution_cost(new_solution)
            
            # 接受更好的解
            if new_cost < current_cost:
                current_solution = new_solution
                current_cost = new_cost
        
        return current_solution
    
    def _swap_customers(self, solution):
        """交换两个路线中的客户"""
        if len(solution.routes) < 2:
            return solution
        
        # 随机选择两条路线
        route1_idx = random.randint(0, len(solution.routes) - 1)
        route2_idx = random.randint(0, len(solution.routes) - 1)
        while route1_idx == route2_idx:
            route2_idx = random.randint(0, len(solution.routes) - 1)
        
        route1 = solution.routes[route1_idx]
        route2 = solution.routes[route2_idx]
        
        if len(route1.stops) < 1 or len(route2.stops) < 1:
            return solution
        
        # 随机选择两个客户
        stop1_idx = random.randint(0, len(route1.stops) - 1)
        stop2_idx = random.randint(0, len(route2.stops) - 1)
        
        # 交换客户
        new_routes = solution.routes.copy()
        new_route1 = Route(vehicle_type=route1.vehicle_type, stops=route1.stops.copy())
        new_route2 = Route(vehicle_type=route2.vehicle_type, stops=route2.stops.copy())
        
        # 交换停靠点
        new_route1.stops[stop1_idx], new_route2.stops[stop2_idx] = new_route2.stops[stop2_idx], new_route1.stops[stop1_idx]
        
        # 检查容量约束
        if self._check_route_capacity(new_route1) and self._check_route_capacity(new_route2):
            new_routes[route1_idx] = new_route1
            new_routes[route2_idx] = new_route2
            return Solution(routes=new_routes, 
                          unassigned_orders=solution.unassigned_orders, 
                          total_cost=0, 
                          vehicle_usage=self._calculate_vehicle_usage(new_routes))
        
        return solution
    
    def _insert_customer(self, solution):
        """将一个客户从一条路线插入到另一条路线"""
        if len(solution.routes) < 2:
            return solution
        
        # 随机选择两条路线
        route1_idx = random.randint(0, len(solution.routes) - 1)
        route2_idx = random.randint(0, len(solution.routes) - 1)
        while route1_idx == route2_idx:
            route2_idx = random.randint(0, len(solution.routes) - 1)
        
        route1 = solution.routes[route1_idx]
        route2 = solution.routes[route2_idx]
        
        if len(route1.stops) < 1:
            return solution
        
        # 随机选择一个客户
        stop_idx = random.randint(0, len(route1.stops) - 1)
        stop = route1.stops[stop_idx]
        
        # 创建新路线
        new_routes = solution.routes.copy()
        new_route1 = Route(vehicle_type=route1.vehicle_type, stops=[s for i, s in enumerate(route1.stops) if i != stop_idx])
        new_route2 = Route(vehicle_type=route2.vehicle_type, stops=route2.stops.copy())
        
        # 插入到随机位置
        insert_pos = random.randint(0, len(new_route2.stops))
        new_route2.stops.insert(insert_pos, stop)
        
        # 检查容量约束
        if self._check_route_capacity(new_route1) and self._check_route_capacity(new_route2):
            new_routes[route1_idx] = new_route1
            new_routes[route2_idx] = new_route2
            return Solution(routes=new_routes, 
                          unassigned_orders=solution.unassigned_orders, 
                          total_cost=0, 
                          vehicle_usage=self._calculate_vehicle_usage(new_routes))
        
        return solution
    
    def _remove_and_reinsert(self, solution):
        """移除一个客户并重新插入到同一路线的不同位置"""
        # 随机选择一条路线
        route_idx = random.randint(0, len(solution.routes) - 1)
        route = solution.routes[route_idx]
        
        if len(route.stops) < 2:
            return solution
        
        # 随机选择一个客户
        stop_idx = random.randint(0, len(route.stops) - 1)
        stop = route.stops[stop_idx]
        
        # 创建新路线
        new_routes = solution.routes.copy()
        new_route = Route(vehicle_type=route.vehicle_type, stops=[s for i, s in enumerate(route.stops) if i != stop_idx])
        
        # 插入到随机位置
        insert_pos = random.randint(0, len(new_route.stops))
        new_route.stops.insert(insert_pos, stop)
        
        # 检查容量约束
        if self._check_route_capacity(new_route):
            new_routes[route_idx] = new_route
            return Solution(routes=new_routes, 
                          unassigned_orders=solution.unassigned_orders, 
                          total_cost=0, 
                          vehicle_usage=self._calculate_vehicle_usage(new_routes))
        
        return solution
    
    def _2_opt(self, solution):
        """2-opt交换优化"""
        # 随机选择一条路线
        route_idx = random.randint(0, len(solution.routes) - 1)
        route = solution.routes[route_idx]
        
        if len(route.stops) < 2:
            return solution
        
        # 随机选择两个位置
        i = random.randint(0, len(route.stops) - 1)
        j = random.randint(0, len(route.stops) - 1)
        while i == j:
            j = random.randint(0, len(route.stops) - 1)
        
        # 确保i < j
        if i > j:
            i, j = j, i
        
        # 创建新路线
        new_routes = solution.routes.copy()
        new_stops = route.stops[:i] + route.stops[i:j+1][::-1] + route.stops[j+1:]
        new_route = Route(vehicle_type=route.vehicle_type, stops=new_stops)
        
        # 检查容量约束
        if self._check_route_capacity(new_route):
            new_routes[route_idx] = new_route
            return Solution(routes=new_routes, 
                          unassigned_orders=solution.unassigned_orders, 
                          total_cost=0, 
                          vehicle_usage=self._calculate_vehicle_usage(new_routes))
        
        return solution
    
    def _change_vehicle_type(self, solution):
        """改变路线的车辆类型"""
        # 随机选择一条路线
        route_idx = random.randint(0, len(solution.routes) - 1)
        route = solution.routes[route_idx]
        
        # 随机选择新的车辆类型
        new_vehicle_type = random.choice([1, 2, 3, 4, 5])
        while new_vehicle_type == route.vehicle_type:
            new_vehicle_type = random.choice([1, 2, 3, 4, 5])
        
        # 创建新路线
        new_routes = solution.routes.copy()
        new_route = Route(vehicle_type=new_vehicle_type, stops=route.stops.copy())
        
        # 检查容量约束
        if self._check_route_capacity(new_route):
            new_routes[route_idx] = new_route
            return Solution(routes=new_routes, 
                          unassigned_orders=solution.unassigned_orders, 
                          total_cost=0, 
                          vehicle_usage=self._calculate_vehicle_usage(new_routes))
        
        return solution
    
    def _swap_vehicle_assignments(self, solution):
        """交换两条路线的车辆类型"""
        if len(solution.routes) < 2:
            return solution
        
        # 随机选择两条路线
        route1_idx = random.randint(0, len(solution.routes) - 1)
        route2_idx = random.randint(0, len(solution.routes) - 1)
        while route1_idx == route2_idx:
            route2_idx = random.randint(0, len(solution.routes) - 1)
        
        route1 = solution.routes[route1_idx]
        route2 = solution.routes[route2_idx]
        
        # 创建新路线
        new_routes = solution.routes.copy()
        new_route1 = Route(vehicle_type=route2.vehicle_type, stops=route1.stops.copy())
        new_route2 = Route(vehicle_type=route1.vehicle_type, stops=route2.stops.copy())
        
        # 检查容量约束
        if self._check_route_capacity(new_route1) and self._check_route_capacity(new_route2):
            new_routes[route1_idx] = new_route1
            new_routes[route2_idx] = new_route2
            return Solution(routes=new_routes, 
                          unassigned_orders=solution.unassigned_orders, 
                          total_cost=0, 
                          vehicle_usage=self._calculate_vehicle_usage(new_routes))
        
        return solution
    
    def _split_route(self, solution):
        """将一条路线拆分为两条路线"""
        # 随机选择一条路线
        route_idx = random.randint(0, len(solution.routes) - 1)
        route = solution.routes[route_idx]
        
        if len(route.stops) < 2:
            return solution
        
        # 随机选择拆分点
        split_point = random.randint(1, len(route.stops) - 1)
        
        # 创建两条新路线
        new_routes = solution.routes.copy()
        new_route1 = Route(vehicle_type=route.vehicle_type, stops=route.stops[:split_point])
        new_route2 = Route(vehicle_type=route.vehicle_type, stops=route.stops[split_point:])
        
        # 检查容量约束
        if self._check_route_capacity(new_route1) and self._check_route_capacity(new_route2):
            new_routes[route_idx] = new_route1
            new_routes.append(new_route2)
            return Solution(routes=new_routes, 
                          unassigned_orders=solution.unassigned_orders, 
                          total_cost=0, 
                          vehicle_usage=self._calculate_vehicle_usage(new_routes))
        
        return solution
    
    def _merge_routes(self, solution):
        """合并两条路线为一条路线"""
        if len(solution.routes) < 2:
            return solution
        
        # 随机选择两条路线
        route1_idx = random.randint(0, len(solution.routes) - 1)
        route2_idx = random.randint(0, len(solution.routes) - 1)
        while route1_idx == route2_idx:
            route2_idx = random.randint(0, len(solution.routes) - 1)
        
        route1 = solution.routes[route1_idx]
        route2 = solution.routes[route2_idx]
        
        # 确保车辆类型相同
        if route1.vehicle_type != route2.vehicle_type:
            return solution
        
        # 创建新路线
        new_routes = [r for i, r in enumerate(solution.routes) if i not in [route1_idx, route2_idx]]
        merged_stops = route1.stops + route2.stops
        new_route = Route(vehicle_type=route1.vehicle_type, stops=merged_stops)
        
        # 检查容量约束
        if self._check_route_capacity(new_route):
            new_routes.append(new_route)
            return Solution(routes=new_routes, 
                          unassigned_orders=solution.unassigned_orders, 
                          total_cost=0, 
                          vehicle_usage=self._calculate_vehicle_usage(new_routes))
        
        return solution
    
    def _reorder_customers(self, solution):
        """重新排序路线中的客户"""
        # 随机选择一条路线
        route_idx = random.randint(0, len(solution.routes) - 1)
        route = solution.routes[route_idx]
        
        if len(route.stops) < 2:
            return solution
        
        # 随机重排序
        new_stops = route.stops.copy()
        random.shuffle(new_stops)
        
        # 创建新路线
        new_routes = solution.routes.copy()
        new_route = Route(vehicle_type=route.vehicle_type, stops=new_stops)
        
        # 检查容量约束
        if self._check_route_capacity(new_route):
            new_routes[route_idx] = new_route
            return Solution(routes=new_routes, 
                          unassigned_orders=solution.unassigned_orders, 
                          total_cost=0, 
                          vehicle_usage=self._calculate_vehicle_usage(new_routes))
        
        return solution
    
    def _adjust_service_times(self, solution):
        """调整客户的服务时间"""
        # 随机选择一条路线
        route_idx = random.randint(0, len(solution.routes) - 1)
        route = solution.routes[route_idx]
        
        if len(route.stops) < 1:
            return solution
        
        # 随机选择一个停靠点
        stop_idx = random.randint(0, len(route.stops) - 1)
        stop = route.stops[stop_idx]
        
        # 随机调整服务时间（±5分钟）
        time_adjustment = random.uniform(-5/60, 5/60)  # 转换为小时
        
        # 创建新路线
        new_routes = solution.routes.copy()
        new_stops = route.stops.copy()
        new_stop = Stop(
            customer_id=stop.customer_id,
            picked_order_ids=stop.picked_order_ids,
            arrival_time=stop.arrival_time + time_adjustment,
            start_service_time=stop.start_service_time + time_adjustment,
            departure_time=stop.departure_time + time_adjustment,
            cumulative_weight=stop.cumulative_weight,
            cumulative_volume=stop.cumulative_volume
        )
        new_stops[stop_idx] = new_stop
        new_route = Route(vehicle_type=route.vehicle_type, stops=new_stops)
        
        new_routes[route_idx] = new_route
        return Solution(routes=new_routes, 
                      unassigned_orders=solution.unassigned_orders, 
                      total_cost=0, 
                      vehicle_usage=self._calculate_vehicle_usage(new_routes))
    
    def _check_route_capacity(self, route):
        """检查路线是否满足容量约束"""
        vehicle_name = self.vehicle_mapping[route.vehicle_type]
        capacity = self.vehicle_capacities[vehicle_name]
        
        # 计算总重量和总体积
        total_weight = sum(stop.cumulative_weight for stop in route.stops)
        total_volume = sum(stop.cumulative_volume for stop in route.stops)
        
        return total_weight <= capacity['Q'] * self.param and total_volume <= capacity['U'] * self.param
    
    def _calculate_solution_cost(self, solution):
        """计算解决方案的总成本"""
        total_cost = 0
        for route in solution.routes:
            total_cost += self._calculate_route_cost(route)
        total_cost += 400 * len(solution.routes)  # 车辆固定成本
        return total_cost
    
    def _calculate_route_cost(self, route):
        """计算路线的成本"""
        vehicle_type = route.vehicle_type
        Q = self.vehicle_capacities[self.vehicle_mapping[vehicle_type]]['weight']
        total_energy_cost = 0.0
        total_carbon_cost = 0.0
        total_user_cost = 0.0
        
        # 遍历路线中的站点，计算相邻站点间的能源成本
        for i in range(len(route.stops) - 1):
            current_stop = route.stops[i]
            next_stop = route.stops[i + 1]
            
            # 获取客户ID和距离
            current_customer_id = current_stop.customer_id
            next_customer_id = next_stop.customer_id
            distance = self.distance_matrix[current_customer_id][next_customer_id]
            
            # 计算速度和能源消耗
            v = current_stop.v
            # 根据车辆类型选择能源消耗计算函数
            if route.vehicle_type in [1, 3, 4]:  # 油车
                energy_consumption = calculate_fuel_consumption(v)
            elif route.vehicle_type in [2, 5]:  # 电车
                energy_consumption = calculate_electricity_consumption(v)
            
            price, carbon_factor, pa = Price(route.vehicle_type)
            # 计算能源成本
            energy_cost = (distance / 100) * energy_consumption * (current_stop.cumulative_weight / Q * pa + 1)
            
            segment_energy_cost = energy_cost * price
            total_energy_cost += segment_energy_cost

            segment_carbon_cost = energy_cost * carbon_factor * 0.65
            total_carbon_cost += segment_carbon_cost

            # 计算用户成本
            segment_user_cost = current_stop.calculate_user_cost(self.customers)
            total_user_cost += segment_user_cost
        
        # 补充返回时成本
        if route.stops:
            return_energy_cost = (self.distance_matrix[0, route.stops[-1].customer_id] / 100) * energy_consumption * (current_stop.cumulative_weight / Q * pa + 1)
            return_energy_cost = return_energy_cost * price
            total_energy_cost += return_energy_cost
            total_carbon_cost += return_energy_cost * carbon_factor * 0.65

        total_cost = total_energy_cost + total_carbon_cost + total_user_cost
        
        return total_cost
    
    def _calculate_vehicle_usage(self, routes):
        """计算车辆使用情况"""
        vehicle_usage = {}
        for route in routes:
            vehicle_usage[route.vehicle_type] = vehicle_usage.get(route.vehicle_type, 0) + 1
        return vehicle_usage
