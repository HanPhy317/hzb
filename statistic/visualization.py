import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['axes.titlesize'] = 18
plt.rcParams['axes.labelsize'] = 14
plt.rcParams['xtick.labelsize'] = 12
plt.rcParams['ytick.labelsize'] = 12

COLORS = {
    'time_window': '#3498db',
    'free_time': '#ecf0f1',
    'grid': '#bdc3c7',
    'text': '#2c3e50',
    'background': '#ffffff'
}


def visualize_time_windows():
    file_path = r'd:/pythoncode/hzb/dataset/时间窗.xlsx'
    try:
        df = pd.read_excel(file_path)
    except Exception as e:
        print(f"读取文件失败: {e}")
        return
    
    print("数据结构:")
    print(df.head())
    print("\n列名:", df.columns.tolist())
    
    required_columns = ['客户编号', '开始时间', '结束时间']
    for col in required_columns:
        if col not in df.columns:
            print(f"文件中缺少必要的列: {col}")
            return
    
    df['开始时间'] = pd.to_datetime(df['开始时间'])
    df['结束时间'] = pd.to_datetime(df['结束时间'])
    df = df.sort_values('客户编号')
    
    clients = df['客户编号'].unique()
    client_data = []
    
    for client in clients:
        client_df = df[df['客户编号'] == client]
        start_hour = client_df['开始时间'].dt.hour.min() + client_df['开始时间'].dt.minute.min() / 60
        end_hour = client_df['结束时间'].dt.hour.max() + client_df['结束时间'].dt.minute.max() / 60
        
        client_data.append({
            'client': client,
            'start': start_hour,
            'end': end_hour
        })
    
    min_start = min(data['start'] for data in client_data)
    max_end = max(data['end'] for data in client_data)
    x_min = int(min_start) - 2
    x_max = int(max_end) + 2
    
    fig = plt.figure(figsize=(16, len(clients) * 0.8))
    ax = fig.add_subplot(111)
    
    ax.set_facecolor(COLORS['background'])
    fig.patch.set_facecolor(COLORS['background'])
    
    y_ticks = np.arange(len(client_data))
    y_labels = [f'客户 {data["client"]}' for data in client_data]
    ax.set_yticks(y_ticks)
    ax.set_yticklabels(y_labels, color=COLORS['text'])
    
    ax.set_xlim(x_min, x_max)
    ax.set_xticks(range(x_min, x_max + 1, 2))
    ax.set_xlabel('时间 (小时)', fontsize=14, color=COLORS['text'], labelpad=10)
    ax.set_ylabel('客户编号', fontsize=14, color=COLORS['text'], labelpad=10)
    
    ax.grid(axis='x', linestyle='--', alpha=0.5, color=COLORS['grid'])
    ax.grid(axis='y', linestyle='--', alpha=0.3, color=COLORS['grid'])
    
    for i, data in enumerate(client_data):
        duration = data['end'] - data['start']
        
        ax.barh(i, duration, left=data['start'], height=0.6, 
                color=COLORS['time_window'], alpha=0.85, 
                edgecolor='white', linewidth=1.5)
        
        ax.text(data['start'] - 0.3, i, f"{data['start']:.1f}h", 
                ha='right', va='center', fontsize=10, color=COLORS['text'])
        ax.text(data['end'] + 0.3, i, f"{data['end']:.1f}h", 
                ha='left', va='center', fontsize=10, color=COLORS['text'])
    
    ax.set_title('客户时间窗甘特图', fontsize=20, color=COLORS['text'], pad=20)
    
    legend_elements = [
        Patch(facecolor=COLORS['time_window'], edgecolor='white', alpha=0.85, label='时间窗')
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=12, frameon=True, framealpha=0.9, facecolor='white')
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    plt.tight_layout()
    plt.subplots_adjust(top=0.92, bottom=0.1, left=0.1, right=0.95)
    
    output_path = r'd:/pythoncode/hzb/statistic/时间窗甘特图.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"\n图像已保存至: {output_path}")
    
    plt.show()
    
    print("\n客户时间窗信息:")
    for data in client_data:
        print(f"客户 {data['client']}: {data['start']:.1f}h - {data['end']:.1f}h")


if __name__ == "__main__":
    visualize_time_windows()