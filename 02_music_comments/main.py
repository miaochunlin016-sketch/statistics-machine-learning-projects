"""
网易云音乐评论数量与歌曲语种关系分析 - 主程序

功能：整合数据采集、处理、分析、可视化的完整流程
作者：数据分析项目
"""
import os
import sys
import logging
import pandas as pd
import warnings
warnings.filterwarnings('ignore')

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_directories():
    """创建必要的目录结构"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dirs = [
        'data/raw',
        'data/processed',
        'output/charts',
        'output/reports'
    ]
    for d in dirs:
        full_path = os.path.join(base_dir, d)
        os.makedirs(full_path, exist_ok=True)
    logger.info("目录结构已创建")


def step1_crawl_data():
    """步骤1: 数据采集"""
    logger.info("=" * 60)
    logger.info("步骤1: 数据采集")
    logger.info("=" * 60)
    
    from crawler.netease_spider import NeteaseSpider
    
    spider = NeteaseSpider()
    songs = spider.crawl_top_songs(count=10000)
    spider.save_to_csv(songs, 'data/raw/netease_songs_raw.csv')
    
    logger.info(f"采集完成: {len(songs)} 条数据")
    return songs


def step2_process_data():
    """步骤2: 数据处理"""
    logger.info("=" * 60)
    logger.info("步骤2: 数据处理")
    logger.info("=" * 60)
    
    from processing.data_processor import DataProcessor
    
    processor = DataProcessor()
    df = processor.process(
        'data/raw/netease_songs_raw.csv',
        'data/processed/netease_songs_processed.csv'
    )
    
    return df


def step3_analyze_data(input_path=None):
    """步骤3: 数据分析"""
    logger.info("=" * 60)
    logger.info("步骤3: 数据分析")
    logger.info("=" * 60)
    
    from analysis.analyzer import DataAnalyzer
    
    if input_path is None:
        input_path = 'data/processed/netease_songs_processed.csv'
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    full_path = os.path.join(base_dir, input_path)
    
    df = pd.read_csv(full_path)
    analyzer = DataAnalyzer(df)
    
    results = analyzer.run_full_analysis()
    conclusions = analyzer.generate_conclusions()
    
    return results, conclusions


def step4_visualize_data(input_path=None):
    """步骤4: 数据可视化"""
    logger.info("=" * 60)
    logger.info("步骤4: 数据可视化")
    logger.info("=" * 60)
    
    from visualization.visualizer import DataVisualizer
    
    if input_path is None:
        input_path = 'data/processed/netease_songs_processed.csv'
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    full_path = os.path.join(base_dir, input_path)
    
    df = pd.read_csv(full_path)
    visualizer = DataVisualizer(df)
    visualizer.output_dir = os.path.join(base_dir, 'output/charts/')
    visualizer.generate_all_charts()
    
    logger.info("可视化完成，图表已保存")


def step5_spark_analysis(input_path=None):
    """步骤5: Spark并行计算"""
    logger.info("=" * 60)
    logger.info("步骤5: Spark并行计算")
    logger.info("=" * 60)
    
    from spark_jobs.spark_analysis import SparkAnalyzer
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    if input_path is None:
        input_path = os.path.join(base_dir, 'data/processed/netease_songs_processed.csv')
    
    output_path = os.path.join(base_dir, 'output/spark_results/')
    
    analyzer = SparkAnalyzer()
    try:
        analyzer.run_analysis(input_path, output_path)
    finally:
        analyzer.stop()


def generate_report(conclusions):
    """生成分析报告"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    report = """# 网易云音乐评论数量与歌曲语种关系分析报告

## 一、研究背景
本研究旨在分析网易云音乐平台上不同语种歌曲的评论数量分布，
探究语种与用户互动（评论）之间的关系。

## 二、数据来源
- 数据来源：网易云音乐API
- 数据量：100条歌曲记录（示例数据）
- 字段数：12个核心字段
- 语种分类：华语、英语、日语、韩语、粤语、其他

## 三、主要发现
"""
    for c in conclusions:
        report += f"\n{c}"
    
    report += """

## 四、统计检验结果
- 单因素方差分析(ANOVA)：检验不同语种评论数均值差异
- 卡方检验：检验语种与评论等级的独立性
- 相关分析：计算语种与评论数的相关系数

## 五、管理决策建议
1. **内容运营**：针对评论活跃度高的语种，增加相关歌曲推荐
2. **用户运营**：对评论较少的语种，可通过运营活动提升用户参与度
3. **个性化推荐**：结合用户画像和语种偏好，进行精准的内容推荐
4. **社区建设**：利用高评论歌曲打造话题，增强用户粘性
5. **版权策略**：重点投入评论活跃语种的优质版权

## 六、研究局限
1. 数据采集时间有限，可能存在时效性问题
2. 语种判断基于简单规则，可能存在误差
3. 未考虑歌曲发布时间对评论数的影响
4. 样本量有限，结论需更大数据集验证

## 七、后续研究方向
1. 扩大数据采集规模至10万+
2. 引入时间序列分析评论增长趋势
3. 结合歌词文本进行情感分析
4. 构建评论数预测模型
"""
    
    report_path = os.path.join(base_dir, 'output/reports/analysis_report.md')
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    logger.info(f"分析报告已生成: {report_path}")


def run_with_sample_data():
    """使用示例数据运行完整分析流程"""
    logger.info("=" * 60)
    logger.info("使用示例数据运行分析")
    logger.info("=" * 60)
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 数据处理
    from processing.data_processor import DataProcessor
    processor = DataProcessor()
    
    input_path = os.path.join(base_dir, 'data/sample_data.csv')
    output_path = os.path.join(base_dir, 'data/processed/sample_processed.csv')
    
    df = processor.process(input_path, output_path)
    
    # 数据分析
    from analysis.analyzer import DataAnalyzer
    analyzer = DataAnalyzer(df)
    results = analyzer.run_full_analysis()
    conclusions = analyzer.generate_conclusions()
    
    # 生成报告
    generate_report(conclusions)
    
    # 可视化（如果pyecharts已安装）
    try:
        from visualization.visualizer import DataVisualizer
        visualizer = DataVisualizer(df)
        visualizer.output_dir = os.path.join(base_dir, 'output/charts/')
        visualizer.generate_all_charts()
        logger.info("可视化图表已生成")
    except ImportError as e:
        logger.warning(f"可视化模块导入失败: {e}")
        logger.info("请安装 pyecharts: pip install pyecharts")
    
    return results, conclusions


def main():
    """主函数"""
    logger.info("=" * 60)
    logger.info("网易云音乐评论数量与歌曲语种关系分析")
    logger.info("=" * 60)
    
    # 创建目录
    create_directories()
    
    # 使用示例数据运行
    results, conclusions = run_with_sample_data()
    
    logger.info("=" * 60)
    logger.info("分析流程完成！")
    logger.info("=" * 60)
    logger.info("输出文件:")
    logger.info("  - 处理后数据: data/processed/sample_processed.csv")
    logger.info("  - 分析报告: output/reports/analysis_report.md")
    logger.info("  - 可视化图表: output/charts/")
    
    return results, conclusions


if __name__ == "__main__":
    main()
