import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

def analyze_weight_volume_relationship():
    """
    读取订单信息.xlsx文件，分析重量与体积的关系并绘制散点图
    """
    # 读取Excel文件
    file_path = r'd:/pythoncode/hzb/dataset/订单信息.xlsx'
    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        print(f"读取文件失败: {e}")
        return
    
    # 检查必要的列是否存在
    required_columns = ['订单编号', '重量', '体积', '目标客户编号']
    for col in required_columns:
        if col not in df.columns:
            print(f"文件中缺少必要的列: {col}")
            return
    
    # 过滤掉重量或体积有缺失的行
    df_clean = df.dropna(subset=['重量', '体积'])
    
    # 检查过滤后是否有数据
    if len(df_clean) == 0:
        print("没有有效的重量和体积数据")
        return
    
    # 提取重量和体积数据
    weights = df_clean['重量']
    volumes = df_clean['体积']
    
    # 直线拟合
    coefficients = np.polyfit(weights, volumes, 1)
    slope = coefficients[0]
    intercept = coefficients[1]
    
    # 计算拟合值
    y_fit = np.polyval(coefficients, weights)
    
    # 计算相关系数R²
    correlation_matrix = np.corrcoef(weights, volumes)
    correlation_xy = correlation_matrix[0, 1]
    r_squared = correlation_xy**2
    
    # 绘制散点图
    plt.figure(figsize=(10, 6))
    plt.scatter(weights, volumes, alpha=0.6, s=20, c='blue',marker='+')
    
    # 绘制拟合直线
    plt.plot(weights, y_fit, 'r-', linewidth=2, label=f'拟合直线: y = {slope:.4f}x + {intercept:.4f}')
    
    plt.title('重量与体积的关系', fontsize=16)
    plt.xlabel('重量', fontsize=14)
    plt.ylabel('体积', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(fontsize=12)
    
    # 添加R²值
    plt.text(0.05, 0.95, f'$R^2 = {r_squared:.4f}$', transform=plt.gca().transAxes,fontsize=12, bbox=dict(facecolor='white', alpha=0.8))
    
    # 保存图像
    output_path = r'd:/pythoncode/hzb/statistic/重量与体积关系图.png'
    plt.savefig(output_path, dpi=300)
    plt.close()
    print(f"图像已保存至: {output_path}")
    
    # 显示图像
    plt.show()
    
    # 打印数据统计信息
    print("\n数据统计信息:")
    print(f"总记录数: {len(df)}")
    print(f"有效记录数: {len(df_clean)}")
    print(f"重量范围: {weights.min():.2f} - {weights.max():.2f}")
    print(f"体积范围: {volumes.min():.2f} - {volumes.max():.2f}")
    print(f"\n拟合结果:")
    print(f"斜率: {slope:.4f}")
    print(f"截距: {intercept:.4f}")
    print(f"R²值: {r_squared:.4f}")


def complement_missing_data():
    """
    根据线性拟合结果补全缺失的重量或体积数据
    """
    # 读取Excel文件
    file_path = r'd:/pythoncode/hzb/dataset/订单信息.xlsx'
    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        print(f"读取文件失败: {e}")
        return
    
    # 检查必要的列是否存在
    required_columns = ['订单编号', '重量', '体积', '目标客户编号']
    for col in required_columns:
        if col not in df.columns:
            print(f"文件中缺少必要的列: {col}")
            return
    
    # 过滤掉重量和体积都缺失的行
    df_no_both_missing = df.dropna(subset=['重量', '体积'], how='all')
    
    # 提取有完整数据的行进行拟合
    df_clean = df_no_both_missing.dropna(subset=['重量', '体积'])
    
    # 检查是否有足够的数据进行拟合
    if len(df_clean) < 2:
        print("数据不足，无法进行拟合")
        return
    
    # 直线拟合
    weights = df_clean['重量']
    volumes = df_clean['体积']
    coefficients = np.polyfit(weights, volumes, 1)
    slope = coefficients[0]
    intercept = coefficients[1]
    
    # 复制数据框以进行补全
    df_completed = df_no_both_missing.copy()
    
    # 补全缺失的体积数据（已知重量）
    volume_missing_mask = df_completed['体积'].isna() & df_completed['重量'].notna()
    df_completed.loc[volume_missing_mask, '体积'] = df_completed.loc[volume_missing_mask, '重量'] * slope + intercept
    
    # 补全缺失的重量数据（已知体积）
    weight_missing_mask = df_completed['重量'].isna() & df_completed['体积'].notna()
    df_completed.loc[weight_missing_mask, '重量'] = (df_completed.loc[weight_missing_mask, '体积'] - intercept) / slope
    
    # 计算补全的记录数
    volume_completed = volume_missing_mask.sum()
    weight_completed = weight_missing_mask.sum()
    
    # 保存补全后的数据
    output_file = r'd:/pythoncode/hzb/dataset/订单信息_补全.xlsx'
    try:
        df_completed.to_excel(output_file, index=False)
        print(f"补全后的数据已保存至: {output_file}")
    except Exception as e:
        print(f"保存文件失败: {e}")
        return
    
    # 打印补全信息
    print(f"\n补全信息:")
    print(f"原始记录数: {len(df)}")
    print(f"有效记录数（至少有一个值）: {len(df_no_both_missing)}")
    print(f"补全的体积数据: {volume_completed} 条")
    print(f"补全的重量数据: {weight_completed} 条")
    print(f"补全后总记录数: {len(df_completed)}")
    print(f"\n拟合参数:")
    print(f"斜率: {slope:.4f}")
    print(f"截距: {intercept:.4f}")


def main():
    """
    主函数，执行分析和补全
    """
    # 首先执行分析
    analyze_weight_volume_relationship()
    print("\n" + "-" * 50 + "\n")
    # 然后执行补全
    complement_missing_data()


if __name__ == "__main__":
    main()
