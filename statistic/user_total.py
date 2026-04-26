import pandas as pd
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False


def analyze_user_totals():
    """
    统计每个用户的总重量和总体积，并绘制折线图
    """
    # 读取补全后的Excel文件
    file_path = r'd:/pythoncode/hzb/dataset/订单信息_补全.xlsx'
    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        print(f"读取文件失败: {e}")
        return
    
    # 检查必要的列是否存在
    required_columns = ['目标客户编号', '重量', '体积']
    for col in required_columns:
        if col not in df.columns:
            print(f"文件中缺少必要的列: {col}")
            return
    
    # 按用户编号分组，计算总重量和总体积
    user_stats = df.groupby('目标客户编号').agg({
        '重量': 'sum',
        '体积': 'sum'
    }).reset_index()
    
    # 按用户编号排序
    user_stats = user_stats.sort_values('目标客户编号')
    
    # 创建图像
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
    
    # 绘制总重量折线图
    ax1.plot(user_stats['目标客户编号'].astype(str), user_stats['重量'], 
             marker='o', linestyle='-', linewidth=2, markersize=6, color='blue')
    ax1.set_title('各用户总重量', fontsize=16)
    ax1.set_xlabel('用户编号', fontsize=14)
    ax1.set_ylabel('总重量', fontsize=14)
    ax1.grid(True, linestyle='--', alpha=0.7)
    ax1.tick_params(axis='x', rotation=45)
    
    # 绘制总体积折线图
    ax2.plot(user_stats['目标客户编号'].astype(str), user_stats['体积'], 
             marker='s', linestyle='-', linewidth=2, markersize=6, color='green')
    ax2.set_title('各用户总体积', fontsize=16)
    ax2.set_xlabel('用户编号', fontsize=14)
    ax2.set_ylabel('总体积', fontsize=14)
    ax2.grid(True, linestyle='--', alpha=0.7)
    ax2.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    
    # 保存图像
    output_path = r'd:/pythoncode/hzb/statistic/用户总重量和总体积折线图.png'
    plt.savefig(output_path, dpi=300)
    plt.close()
    print(f"图像已保存至: {output_path}")
    
    # 显示图像
    plt.show()
    
    # 打印统计信息
    print("\n用户统计信息:")
    print(f"用户总数: {len(user_stats)}")
    print(f"\n总重量排名前5的用户:")
    top_weight = user_stats.nlargest(5, '重量')
    for idx, row in top_weight.iterrows():
        print(f"用户编号: {row['目标客户编号']}, 总重量: {row['重量']:.2f}")
    
    print(f"\n总体积排名前5的用户:")
    top_volume = user_stats.nlargest(5, '体积')
    for idx, row in top_volume.iterrows():
        print(f"用户编号: {row['目标客户编号']}, 总体积: {row['体积']:.2f}")
    
    # 保存统计结果到CSV
    output_csv = r'd:/pythoncode/hzb/statistic/用户统计结果.csv'
    user_stats.to_csv(output_csv, index=False, encoding='utf-8-sig')
    print(f"\n统计结果已保存至: {output_csv}")


def plot_combined_user_totals():
    """
    绘制用户总重量和总体积的组合折线图
    """
    # 读取补全后的Excel文件
    file_path = r'd:/pythoncode/hzb/dataset/订单信息_补全.xlsx'
    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        print(f"读取文件失败: {e}")
        return
    
    # 检查必要的列是否存在
    required_columns = ['目标客户编号', '重量', '体积']
    for col in required_columns:
        if col not in df.columns:
            print(f"文件中缺少必要的列: {col}")
            return
    
    # 按用户编号分组，计算总重量和总体积
    user_stats = df.groupby('目标客户编号').agg({
        '重量': 'sum',
        '体积': 'sum'
    }).reset_index()
    
    # 按用户编号排序
    user_stats = user_stats.sort_values('目标客户编号')
    
    # 创建图像
    plt.figure(figsize=(14, 6))
    
    # 绘制双Y轴折线图
    fig, ax1 = plt.subplots(figsize=(14, 6))
    
    # 绘制总重量折线图
    color1 = 'tab:blue'
    ax1.set_xlabel('用户编号', fontsize=14)
    ax1.set_ylabel('总重量', color=color1, fontsize=14)
    line1 = ax1.plot(user_stats['目标客户编号'].astype(str), user_stats['重量'], 
                     marker='o', linestyle='-', linewidth=2, markersize=6, 
                     color=color1, label='总重量')
    ax1.tick_params(axis='y', labelcolor=color1)
    ax1.tick_params(axis='x', rotation=45)
    ax1.grid(True, linestyle='--', alpha=0.7)
    
    # 创建第二个Y轴
    ax2 = ax1.twinx()
    color2 = 'tab:green'
    ax2.set_ylabel('总体积', color=color2, fontsize=14)
    line2 = ax2.plot(user_stats['目标客户编号'].astype(str), user_stats['体积'], 
                     marker='s', linestyle='-', linewidth=2, markersize=6, 
                     color=color2, label='总体积')
    ax2.tick_params(axis='y', labelcolor=color2)
    
    # 添加图例
    lines = line1 + line2
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc='upper left', fontsize=12)
    
    plt.title('各用户总重量和总体积对比', fontsize=16)
    plt.tight_layout()
    
    # 保存图像
    output_path = r'd:/pythoncode/hzb/statistic/用户总重量和总体积对比图.png'
    plt.savefig(output_path, dpi=300)
    plt.close()
    print(f"对比图已保存至: {output_path}")
    
    # 显示图像
    plt.show()


def main():
    """
    主函数，执行用户统计和绘图
    """
    # 执行用户统计和绘图
    analyze_user_totals()
    print("\n" + "-" * 50 + "\n")
    # 执行组合对比图
    plot_combined_user_totals()


if __name__ == "__main__":
    main()
