import numpy as np
import pandas as pd

class Car:
    def __init__(self, Q, U, N):
        """
        初始化车辆
        :param Q: 车辆载重(kg)
        :param U: 车辆容积(m³)
        :param N: 车辆总数
        """
        self.Q = Q
        self.U = U
        self.N = N

class ElectricCar(Car):
    def __init__(self, Q, U, N):
        super().__init__(Q, U, N)
        self.gamma = 0.501
        self.pe = 1.64

class FuelCar(Car):
    def __init__(self, Q, U, N):
        super().__init__(Q, U, N)
        self.eta = 2.547
        self.pf = 7.61

Pcar1 = FuelCar(3000, 13.5, 60)
Pcar2 = FuelCar(1500, 10.8, 50)
Pcar3 = FuelCar(1250, 6.5, 50)

Ecar1 = ElectricCar(3000, 15, 10)
Ecar2 = ElectricCar(1250, 8.5, 15)

# 定义五类车的载重和容积
vehicles = {
    'Pcar1': {'Q': 3000, 'U': 13.5},
    'Pcar2': {'Q': 1500, 'U': 10.8},
    'Pcar3': {'Q': 1250, 'U': 6.5},
    'Ecar1': {'Q': 3000, 'U': 15},
    'Ecar2': {'Q': 1250, 'U': 8.5}
}


def calculate_vehicle_needs():
    """
    计算每个用户需要的五类车辆数量，并统计总数
    """
    # 读取用户统计结果
    file_path = r'd:/pythoncode/hzb/dataset/用户统计结果.csv'
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        print(f"读取文件失败: {e}")
        return
    
    # 检查必要的列是否存在
    required_columns = ['目标客户编号', '重量', '体积']
    for col in required_columns:
        if col not in df.columns:
            print(f"文件中缺少必要的列: {col}")
            return
    
    # 初始化每类车的总数
    total_vehicles = {
        'Pcar1': 0,
        'Pcar2': 0,
        'Pcar3': 0,
        'Ecar1': 0,
        'Ecar2': 0
    }
    
    # 计算每个用户需要的车辆数量
    user_vehicle_needs = []
    
    for _, row in df.iterrows():
        user_id = row['目标客户编号']
        total_weight = row['重量']
        total_volume = row['体积']
        
        # 计算每类车需要的数量（向上取整）
        vehicle_needs = {}
        for vehicle_name, specs in vehicles.items():
            # 计算载重需求
            weight_needed = np.ceil(total_weight / specs['Q'])
            # 计算容积需求
            volume_needed = np.ceil(total_volume / specs['U'])
            # 取较大值作为需要的车辆数
            vehicle_needs[vehicle_name] = int(max(weight_needed, volume_needed))
        
        # 累加每类车的总数
        for vehicle_name, count in vehicle_needs.items():
            total_vehicles[vehicle_name] += count
        
        # 记录用户的车辆需求
        user_vehicle_needs.append({
            '用户编号': user_id,
            **vehicle_needs
        })
    
    # 打印每个用户的车辆需求
    print("每个用户需要的车辆数量:")
    print("用户编号\tPcar1\tPcar2\tPcar3\tEcar1\tEcar2")
    for user_needs in user_vehicle_needs:
        print(f"{user_needs['用户编号']}\t\t{user_needs['Pcar1']}\t\t{user_needs['Pcar2']}\t\t{user_needs['Pcar3']}\t\t{user_needs['Ecar1']}\t\t{user_needs['Ecar2']}")
    
    # 打印每类车的总数
    print("\n每类车的总数:")
    for vehicle_name, total in total_vehicles.items():
        print(f"{vehicle_name}: {total} 辆")
    
    # 计算五类车的总数量
    total_all_vehicles = sum(total_vehicles.values())
    print(f"\n五类车总数量: {total_all_vehicles} 辆")
    
    # 计算所有用户的总重量和总体积
    total_weight_all = df['重量'].sum()
    total_volume_all = df['体积'].sum()
    print(f"\n所有用户的总重量: {total_weight_all:.2f} kg")
    print(f"所有用户的总体积: {total_volume_all:.2f} m³")
    
    # 计算所有可用车辆的总载重和总容积
    available_vehicles = {
        'Pcar1': {'count': 60, 'Q': 3000, 'U': 13.5},
        'Pcar2': {'count': 50, 'Q': 1500, 'U': 10.8},
        'Pcar3': {'count': 50, 'Q': 1250, 'U': 6.5},
        'Ecar1': {'count': 10, 'Q': 3000, 'U': 15},
        'Ecar2': {'count': 15, 'Q': 1250, 'U': 8.5}
    }
    
    total_available_weight = 0
    total_available_volume = 0
    total_available_cars = 0
    
    print("\n可用车辆详情:")
    for vehicle_name, specs in available_vehicles.items():
        vehicle_weight = specs['count'] * specs['Q']
        vehicle_volume = specs['count'] * specs['U']
        total_available_weight += vehicle_weight
        total_available_volume += vehicle_volume
        total_available_cars += specs['count']
        print(f"{vehicle_name}: {specs['count']} 辆, 总载重: {vehicle_weight} kg, 总容积: {vehicle_volume} m³")
    
    print(f"\n所有可用车辆总计: {total_available_cars} 辆")
    print(f"所有可用车辆总载重: {total_available_weight} kg")
    print(f"所有可用车辆总容积: {total_available_volume} m³")
    
    # 检查是否可以一趟送完（比较总载重和总容积）
    weight_enough = total_available_weight >= total_weight_all
    volume_enough = total_available_volume >= total_volume_all
    
    if weight_enough and volume_enough:
        print("\n结论: 所有车辆一起使用，可以一趟送完所有订单")
    else:
        print("\n结论: 无法一趟送完所有订单，因为:")
        if not weight_enough:
            print(f"  - 总载重不足，需要 {total_weight_all:.2f} kg, 只有 {total_available_weight} kg")
        if not volume_enough:
            print(f"  - 总容积不足，需要 {total_volume_all:.2f} m³, 只有 {total_available_volume} m³")
    
    # 保存计算结果
    result_df = pd.DataFrame(user_vehicle_needs)
    output_path = r'd:/pythoncode/hzb/dataset/用户车辆需求.csv'
    result_df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"\n计算结果已保存至: {output_path}")


if __name__ == "__main__":
    calculate_vehicle_needs()
