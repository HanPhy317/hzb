# 计算一个所需车辆的基数
import random
import numpy as np
from Reader import Order, Customer, Stop, Route, Solution, read_orders, read_customers, read_distance_matrix, get_speed_at_time, calculate_fuel_consumption,calculate_electricity_consumption,Price

"""
优化框架设计

整体框架：
1. 随机初始化种子
2. 局部搜索
3. 扰动
4. 局部搜索
5. 接受/拒绝新解
6. 重复步骤2-5直到收敛

详细步骤说明：

第一步：随机初始化种子
1. 计算车辆基数（基于总重量和总体积需求）
2. 随机选择一个目标客户作为初始节点
3. 采用最近邻插入法构建初始路线：
4. 当当前路线无法再插入更多订单时，创建新路线
5. 重复步骤2-4直到所有订单都被分配

"""

# 车型容量信息
vehicle_capacities = {
    'Pcar1': {'Q': 3000, 'U': 13.5, 'N':60},
    'Pcar2': {'Q': 1500, 'U': 10.8, 'N':50},
    'Pcar3': {'Q': 1250, 'U': 6.5, 'N':50},
    'Ecar1': {'Q': 3000, 'U': 15, 'N':10},
    'Ecar2': {'Q': 1250, 'U': 8.5, 'N':15}
}
param = 0.8 # 预留参数，用于调整容量检查的严格程度
class SeedGenerator:
    def __init__(self, orders, customers, distance_matrix):
        self.orders = orders
        self.customers = customers
        self.distance_matrix = distance_matrix
        self.vehicle_capacities = vehicle_capacities
        self.vehicle_mapping = {
            1: 'Pcar3',  # 小型油车
            2: 'Ecar2',  # 小型电车
            3: 'Pcar2',  # 中型油车
            4: 'Pcar1',  # 大型油车
            5: 'Ecar1'   # 大型电车
        }
    def calculate_vehicle_base(self):
        """
        计算所需车辆的基数
        :return: 使用车辆的类型和数量的字典，键为车辆类型，值为使用数量。
        """
        # 计算总重量和总体积
        total_weight = sum(order.weight for order in self.orders.values())
        total_volume = sum(order.volume for order in self.orders.values())
        
        # 车型映射：类型ID -> 车型名称

        
        # 构建车型容量信息
        type_capacities = {}
        for type_id, vehicle_name in self.vehicle_mapping.items():
            info = self.vehicle_capacities[vehicle_name]
            type_capacities[type_id] = {
                'weight': info['Q'],
                'volume': info['U'],
                'max_count': info['N']
            }
        
        # 计算最小车辆需求（以最大车型为参考）
        max_type = 5
        max_cap = type_capacities[max_type]
        min_vehicles = max(
            np.ceil(total_weight / max_cap['weight']),
            np.ceil(total_volume / max_cap['volume'])
        )
        max_vehicles = max(
            np.ceil(total_weight / type_capacities[1]['weight']),
            np.ceil(total_volume / type_capacities[1]['volume'])
        )
        # 加入随机性：增加0-2辆
        mid = (min_vehicles + max_vehicles) / 2
        total_vehicles = int(mid) + random.randint(0, 2)
        
        # 随机分配车型，考虑数量限制
        vehicle_usage = {}
        remaining = total_vehicles
        available_types = sorted(type_capacities.keys())
        
        # 第一阶段：随机分配
        while remaining > 0 and available_types:
            # 等概率随机选择车型
            vehicle_type = random.choice(available_types)
            
            # 计算可用数量
            max_available = type_capacities[vehicle_type]['max_count']
            current = vehicle_usage.get(vehicle_type, 0)
            available = max_available - current
            
            if available > 0:
                # 分配1-3辆
                count = min(random.randint(1, 3), remaining, available)
                vehicle_usage[vehicle_type] = current + count
                remaining -= count
            else:
                # 车型已用完，移除
                available_types.remove(vehicle_type)
        
        # 第二阶段：处理剩余需求
        if remaining > 0 and available_types:
            for vehicle_type in available_types:
                if remaining <= 0:
                    break
                max_available = type_capacities[vehicle_type]['max_count']
                current = vehicle_usage.get(vehicle_type, 0)
                available = max_available - current
                if available > 0:
                    count = min(remaining, available)
                    vehicle_usage[vehicle_type] = current + count
                    remaining -= count
        
        return vehicle_usage
    
    def _collect_customer_orders(self):
        """
        收集所有客户的订单
        :return: 客户订单字典，键为客户ID，值为订单ID列表
        """
        customer_orders = {}
        for order_id, order in self.orders.items():
            customer_id = order.customer_id
            if customer_id not in customer_orders:
                customer_orders[customer_id] = []
            customer_orders[customer_id].append(order_id)
        return customer_orders
    
    def _can_add_more_to_route(self, route, customer_orders):
        """
        检查路线是否还能添加更多订单
        :param route: 路线
        :param customer_orders: 客户订单字典
        :return: 是否可以添加更多订单
        """
        if not route.stops:
            return True
        
        # 计算当前路线的重量和体积（直接计算所有订单的总重量和总体积）
        total_weight = 0
        total_volume = 0
        for stop in route.stops:
            for order_id in stop.picked_order_ids:
                total_weight += self.orders[order_id].weight
                total_volume += self.orders[order_id].volume
      
        vehicle_name = self.vehicle_mapping[route.vehicle_type]
        capacity = self.vehicle_capacities[vehicle_name]
        
        # 检查是否还有空间
        return total_weight < capacity['Q'] * param and total_volume < capacity['U'] * param
  
    
    
    def _update_stop_cumulative(self, stop, route):
        """
        更新停靠点的累计重量和体积
        :param stop: 停靠点
        :param route: 路线
        """
        # 计算当前停靠点的重量和体积
        stop_weight = sum(self.orders[order_id].weight for order_id in stop.picked_order_ids)
        stop_volume = sum(self.orders[order_id].volume for order_id in stop.picked_order_ids)
        
        # 计算之前的累计值
        if not route.stops:
            previous_weight = 0
            previous_volume = 0
        else:
            last_stop = route.stops[-1]
            previous_weight = last_stop.cumulative_weight
            previous_volume = last_stop.cumulative_volume
        
        # 更新累计值
        stop.cumulative_weight = previous_weight - stop_weight
        stop.cumulative_volume = previous_volume - stop_volume
    
    def _calculate_vehicle_usage(self, routes):
        """计算车辆使用情况"""
        vehicle_usage = {}
        for route in routes:
            vehicle_usage[route.vehicle_type] = vehicle_usage.get(route.vehicle_type, 0) + 1
        return vehicle_usage
        
    def random_initial_seed(self):
        """随机初始化种子"""
        # 1. 计算车辆基数
        vehicle_usage = self.calculate_vehicle_base()

        # 2. 收集所有客户的订单
        customer_orders = self._collect_customer_orders()

        # 3. 复制客户订单，用于拆分
        customer_orders_copy = {k: v.copy() for k, v in customer_orders.items()}

        # 4. 随机初始化路线
        routes = []

        # 5. 根据车辆使用情况创建路线
        for vehicle_type, count in vehicle_usage.items():
            for _ in range(count):
                route = Route(vehicle_type=vehicle_type)
                routes.append(route)

        # 6. 待处理的客户订单，格式：(customer_id, order_ids)
        pending_orders = [(cid, orders.copy()) for cid, orders in customer_orders_copy.items()]
        random.shuffle(pending_orders)

        # 辅助函数：检查车型还可使用的数量
        def _get_type_available_count(vt):
            max_n = self.vehicle_capacities[self.vehicle_mapping[vt]]['N']
            used = vehicle_usage.get(vt, 0)
            return max_n - used

        # 分配订单到路线
        while pending_orders:
            # 取出当前要处理的客户（不立即 pop，后面会更新）
            customer_id, order_ids = pending_orders[0]

            # 一直尝试直到该客户至少被部分装载
            customer_handled = False
            while not customer_handled:
                # 筛选有空位的路线
                available_routes = [r for r in routes if self._can_add_more_to_route(r, customer_orders_copy)]

                # 如果没有可用路线，创建新路线（注意：这里的创建必须保证新路线能装下订单）
                if not available_routes:
                    available_types = [t for t in [1,2,3,4,5] if _get_type_available_count(t) > 0]
                    if not available_types:
                        raise Exception("所有车辆已用尽，无法继续分配！")
                    new_type = random.choice(available_types)
                    vehicle_usage[new_type] = vehicle_usage.get(new_type, 0) + 1
                    new_route = Route(vehicle_type=new_type)
                    routes.append(new_route)
                    available_routes = [new_route]

                # 尝试用这些路线装载，失败则逐条排除
                route = None
                selected = []
                remaining = list(order_ids)  # 初始为全部订单

                # 打乱可用路线顺序，避免总选同一条
                shuffled_routes = list(available_routes)
                random.shuffle(shuffled_routes)

                for r in shuffled_routes:
                    # 计算剩余容量
                    route_cap = self._get_route_capacity(r)
                    current_w = self._current_route_weight(r)
                    current_v = self._current_route_volume(r)
                    rem_w = route_cap['weight'] * param - current_w
                    rem_v = route_cap['volume'] * param - current_v

                    # 尝试选中该客户的所有可能订单
                    temp_selected = []
                    temp_remaining = list(remaining)
                    random.shuffle(temp_remaining)
                    for oid in temp_remaining[:]:
                        order = self.orders[oid]
                        if order.weight <= rem_w and order.volume <= rem_v:
                            temp_selected.append(oid)
                            rem_w -= order.weight
                            rem_v -= order.volume
                            temp_remaining.remove(oid)

                    if temp_selected:  # 只要能装下至少一个订单就选这条路线
                        route = r
                        selected = temp_selected
                        remaining = temp_remaining
                        break  # 成功，跳出路线尝试循环

                # 如果 route 为 None，说明所有可用路线都装不下该客户的任何订单
                if route is None:

                    available_types = [t for t in [1,2,3,4,5] if _get_type_available_count(t) > 0]
                    if not available_types:
                        raise Exception("所有车辆已用尽，但仍无法装载客户订单，可能单个订单超过最大车型容量")
                    new_type = random.choice(available_types)
                    vehicle_usage[new_type] = vehicle_usage.get(new_type, 0) + 1
                    new_route = Route(vehicle_type=new_type)
                    routes.append(new_route)
                    # 重新尝试装载（这次用空车，一定能成功）
                    continue  # 回到 while not customer_handled 的开头
                else:
                    # 成功装载部分订单
                    stop = Stop(customer_id=customer_id, picked_order_ids=selected)
                    route.stops.append(stop)

                    if remaining:
                        # 还有没装完的订单，更新 pending_orders 中该客户的信息
                        for i, (cid, olist) in enumerate(pending_orders):
                            if cid == customer_id:
                                pending_orders[i] = (cid, remaining)
                                break
                    else:
                        # 该客户全部完成，从 pending_orders 中移除
                        pending_orders.pop(0)

                    customer_handled = True  # 本次客户处理完毕，可以进入下一个客户

        # 7. 为每条路线添加起点、终点，并模拟时间
        for route in routes:
            if not route.stops:
                continue

            total_weight = sum(self.orders[oid].weight for stop in route.stops for oid in stop.picked_order_ids)
            total_volume = sum(self.orders[oid].volume for stop in route.stops for oid in stop.picked_order_ids)

            departure_time = 6.0 + random.random() * 2.0

            start_stop = Stop(customer_id=0, picked_order_ids=[])
            start_stop.cumulative_weight = total_weight
            start_stop.cumulative_volume = total_volume
            start_stop.arrival_time = departure_time
            start_stop.departure_time = departure_time
            start_stop.v = 0.0
            route.stops.insert(0, start_stop)

            current_time = departure_time
            for i in range(1, len(route.stops)):
                cur_stop = route.stops[i]
                prev_stop = route.stops[i-1]

                distance = self._get_distance(prev_stop.customer_id, cur_stop.customer_id)
                cur_stop.v = get_speed_at_time(current_time)
                travel_time = distance / cur_stop.v

                cur_stop.arrival_time = current_time + travel_time
                cur_stop.departure_time = cur_stop.arrival_time + 1.0/3.0
                current_time = cur_stop.departure_time

            end_stop = Stop(customer_id=0, picked_order_ids=[])
            end_stop.cumulative_weight = 0.0
            end_stop.cumulative_volume = 0.0

            last_stop = route.stops[-1]
            return_distance = self._get_distance(last_stop.customer_id, 0)
            return_speed = get_speed_at_time(last_stop.departure_time)
            end_stop.v = return_speed
            end_stop.arrival_time = last_stop.departure_time + return_distance / return_speed
            end_stop.departure_time = end_stop.arrival_time
            route.stops.append(end_stop)

        # 8. 计算总成本
        total_cost = sum(self._calculate_route_cost(route) for route in routes)
        total_cost += 400 * len(routes)

        final_vehicle_usage = self._calculate_vehicle_usage(routes)

        return Solution(routes=routes,
                        unassigned_orders=[],
                        total_cost=total_cost,
                        vehicle_usage=final_vehicle_usage)
            
    def _select_next_customer_with_orders(self, route, pending_orders):
        """
        选择下一个客户（最近邻策略）
        :param route: 当前路线
        :param pending_orders: 待处理的客户订单列表
        :return: (customer_id, order_ids) 元组或None
        """
        if not pending_orders:
            return None
            
        if not route.stops:
            # 如果路线为空，随机选择一个客户
            return pending_orders[0]
        
        # 找到最近的客户
        last_customer = route.stops[-1].customer_id
        min_distance = float('inf')
        best_customer = None
        
        for customer_id, order_ids in pending_orders:
            distance = self._get_distance(last_customer, customer_id)
            if distance < min_distance:
                min_distance = distance
                best_customer = (customer_id, order_ids)
        
        return best_customer
    
    def _get_route_capacity(self, route):
        """
        获取路线的容量
        :param route: 路线
        :return: 容量字典
        """
        vehicle_type = route.vehicle_type

        vehicle_name = self.vehicle_mapping[vehicle_type]
        info = self.vehicle_capacities[vehicle_name]
        return {'weight': info['Q'], 'volume': info['U']}
    
    def _split_orders(self, order_ids, route, current_weight, current_volume):
        """
        拆分订单以适应路线容量
        :param order_ids: 订单ID列表
        :param route: 路线
        :param current_weight: 当前路线已使用的重量
        :param current_volume: 当前路线已使用的体积
        :return: (selected_orders, remaining_orders) 元组
        """
        route_capacity = self._get_route_capacity(route)
        max_weight = route_capacity['weight'] * param
        max_volume = route_capacity['volume'] * param
        
        selected_orders = []
        remaining_orders = []
        
        # 计算剩余容量
        remaining_weight = max_weight - current_weight
        remaining_volume = max_volume - current_volume
        
        for order_id in order_ids:
            order = self.orders[order_id]
            order_weight = order.weight
            order_volume = order.volume
            
            if order_weight <= remaining_weight and order_volume <= remaining_volume:
                selected_orders.append(order_id)
                remaining_weight -= order_weight
                remaining_volume -= order_volume
            else:
                remaining_orders.append(order_id)
        
        return selected_orders, remaining_orders
    
    
    def _select_vehicle_type(self, order_count):
        """根据订单数量选择合适的车型"""
        # 简化实现，实际应根据订单重量和体积选择
        if order_count <= 3:
            return 1
        elif order_count <= 6:
            return 2
        elif order_count <= 9:
            return 3
        elif order_count <= 12:
            return 4
        else:
            return 5
    
    def _select_next_customer(self, route, unassigned_customers):
        """选择下一个客户（最近邻策略）"""
        if not route.stops:
            # 如果路线为空，随机选择一个客户
            return random.choice(unassigned_customers)
        
        # 找到最近的客户
        last_customer = route.stops[-1].customer_id
        min_distance = float('inf')
        best_customer = None
        
        for customer_id in unassigned_customers:
            distance = self._get_distance(last_customer, customer_id)
            if distance < min_distance:
                min_distance = distance
                best_customer = customer_id
        return best_customer
    
    def _get_distance(self, customer1_id, customer2_id):
        """获取两个客户之间的距离"""
        # 假设配送中心为0，其他客户从1开始编号，由于0号就是配送中心，所以不用减一，直接用customer_id即可
        if customer1_id == 0:
            return self.distance_matrix[0, customer2_id]
        elif customer2_id == 0:
            return self.distance_matrix[customer1_id, 0]
        else:
            return self.distance_matrix[customer1_id, customer2_id]
    

    
    def _calculate_route_cost(self, route):
        """计算总成本"""
        vehicle_type = route.vehicle_type
        Q = self.vehicle_capacities[self.vehicle_mapping[vehicle_type]]['weight']
        total_energy_cost = 0.0
        total_carbon_cost = 0.0
        totl_user_cost = 0.0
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
            
            price, carbon_factor, pa= Price(route.vehicle_type)    
            # 计算能源成本
            energy_cost = (distance / 100) * energy_consumption * (current_stop.cumulative_weight / Q * pa + 1)
            
            
            segment_energy_cost = energy_cost * price
            total_energy_cost += segment_energy_cost

            segment_carbon_cost = energy_cost * carbon_factor * 0.65
            total_carbon_cost += segment_carbon_cost

            # 计算用户成本
            segment_user_cost = current_stop.calculate_user_cost(self.customers)
            totl_user_cost += segment_user_cost

        total_cost = total_energy_cost + total_carbon_cost + totl_user_cost
        
        return total_cost
    def _current_route_weight(self, route):
        """返回当前路线已装载的总重量"""
        return sum(self.orders[oid].weight for stop in route.stops for oid in stop.picked_order_ids)

    def _current_route_volume(self, route):
        """返回当前路线已装载的总体积"""
        return sum(self.orders[oid].volume for stop in route.stops for oid in stop.picked_order_ids)

