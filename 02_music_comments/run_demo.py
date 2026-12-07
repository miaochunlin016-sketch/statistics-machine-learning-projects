"""
快速演示脚本 - 使用示例数据运行分析
无需安装所有依赖，仅需 pandas, numpy, scipy, sklearn
"""
import os
import sys
import warnings
warnings.filterwarnings('ignore')

# 设置路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

def check_dependencies():
    """检查必要依赖"""
    required = ['pandas', 'numpy', 'scipy', 'sklearn']
    missing = []
    
    for pkg in required:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)
    
    if missing:
        print(f"缺少依赖包: {missing}")
        print(f"请运行: pip install {' '.join(missing)}")
        return False
    return True


def run_demo():
    """运行演示"""
    if not check_dependencies():
        return
    
    import pandas as pd
    
    print("=" * 60)
    print("网易云音乐评论数量与歌曲语种关系分析 - 演示")
    print("=" * 60)
    
    # 创建输出目录
    os.makedirs(os.path.join(BASE_DIR, 'data/processed'), exist_ok=True)
    os.makedirs(os.path.join(BASE_DIR, 'output/reports'), exist_ok=True)
    os.makedirs(os.path.join(BASE_DIR, 'output/charts'), exist_ok=True)
    
    # 1. 数据处理
    print("\n[1/3] 数据处理...")
    from processing.data_processor import DataProcessor
    
    processor = DataProcessor()
    input_file = os.path.join(BASE_DIR, 'data/sample_data.csv')
    output_file = os.path.join(BASE_DIR, 'data/processed/demo_processed.csv')
    
    df = processor.process(input_file, output_file)
    print(f"  处理完成: {len(df)} 条记录, {len(df.columns)} 个字段")
    
    # 2. 数据分析
    print("\n[2/3] 数据分析...")
    from analysis.analyzer import DataAnalyzer
    
    analyzer = DataAnalyzer(df)
    results = analyzer.run_full_analysis()
    conclusions = analyzer.generate_conclusions()
    
    # 3. 生成报告
    print("\n[3/3] 生成报告...")
    report_path = os.path.join(BASE_DIR, 'output/reports/demo_report.md')
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("# 分析报告\n\n## 主要结论\n\n")
        for c in conclusions:
            f.write(f"- {c}\n")
    
    print(f"  报告已保存: {report_path}")
    
    # 输出摘要
    print("\n" + "=" * 60)
    print("分析完成！主要发现:")
    print("=" * 60)
    for c in conclusions:
        print(f"  • {c}")
    
    print("\n输出文件:")
    print(f"  • 处理后数据: data/processed/demo_processed.csv")
    print(f"  • 分析报告: output/reports/demo_report.md")


if __name__ == "__main__":
    run_demo()
