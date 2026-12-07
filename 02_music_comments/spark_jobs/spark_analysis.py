"""
Spark并行计算模块
使用PySpark进行大规模数据处理和分析
"""
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, LongType, FloatType
from pyspark.ml.feature import VectorAssembler, StringIndexer
from pyspark.ml.stat import Correlation
from pyspark.ml.clustering import KMeans
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SparkAnalyzer:
    """Spark分析器"""
    
    def __init__(self, app_name="NeteaseMusic_Analysis"):
        self.spark = SparkSession.builder \
            .appName(app_name) \
            .config("spark.driver.memory", "4g") \
            .config("spark.executor.memory", "4g") \
            .getOrCreate()
        
        self.spark.sparkContext.setLogLevel("WARN")
        logger.info("Spark Session 已创建")
    
    def load_from_hdfs(self, hdfs_path):
        """从HDFS加载数据"""
        logger.info(f"从HDFS加载数据: {hdfs_path}")
        df = self.spark.read.csv(hdfs_path, header=True, inferSchema=True)
        logger.info(f"加载完成: {df.count()} 条记录")
        return df
    
    def load_from_csv(self, csv_path):
        """从本地CSV加载数据"""
        df = self.spark.read.csv(csv_path, header=True, inferSchema=True)
        return df

    def save_to_hdfs(self, df, hdfs_path):
        """保存数据到HDFS"""
        logger.info(f"保存数据到HDFS: {hdfs_path}")
        df.write.mode("overwrite").csv(hdfs_path, header=True)
    
    # ========== 并行数据处理 ==========
    def parallel_clean(self, df):
        """并行数据清洗"""
        logger.info("并行数据清洗...")
        
        # 去重
        df = df.dropDuplicates(['song_id'])
        
        # 处理缺失值
        df = df.na.fill({'comment_count': 0, 'hot_comments': 0})
        df = df.na.fill({'language': '其他'})
        
        # 过滤异常值
        stats = df.select(
            F.percentile_approx('comment_count', 0.99).alias('p99')
        ).collect()[0]
        
        df = df.filter(F.col('comment_count') <= stats['p99'])
        
        return df
    
    # ========== 并行统计分析 ==========
    def parallel_stats(self, df):
        """并行统计分析"""
        logger.info("并行统计分析...")
        
        # 各语种统计
        language_stats = df.groupBy('language').agg(
            F.count('*').alias('count'),
            F.mean('comment_count').alias('avg_comments'),
            F.stddev('comment_count').alias('std_comments'),
            F.min('comment_count').alias('min_comments'),
            F.max('comment_count').alias('max_comments'),
            F.percentile_approx('comment_count', 0.5).alias('median_comments'),
            F.sum('comment_count').alias('total_comments')
        ).orderBy(F.desc('avg_comments'))
        
        logger.info("各语种评论统计:")
        language_stats.show()
        
        return language_stats
    
    def parallel_correlation(self, df):
        """并行相关性计算"""
        logger.info("并行相关性计算...")
        
        # 语种编码
        indexer = StringIndexer(inputCol='language', outputCol='language_idx')
        df = indexer.fit(df).transform(df)
        
        # 特征向量
        assembler = VectorAssembler(
            inputCols=['language_idx', 'comment_count', 'hot_comments'],
            outputCol='features'
        )
        
        df_vector = assembler.transform(df.na.drop())
        
        # 计算相关矩阵
        corr_matrix = Correlation.corr(df_vector, 'features').head()[0]
        logger.info(f"相关矩阵:\n{corr_matrix}")
        
        return corr_matrix
    
    def parallel_clustering(self, df, k=5):
        """并行聚类分析"""
        logger.info(f"并行K-Means聚类 (k={k})...")
        
        # 特征准备
        indexer = StringIndexer(inputCol='language', outputCol='language_idx')
        df = indexer.fit(df).transform(df)
        
        assembler = VectorAssembler(
            inputCols=['language_idx', 'comment_count'],
            outputCol='features'
        )
        df_vector = assembler.transform(df.na.drop())
        
        # K-Means聚类
        kmeans = KMeans(k=k, seed=42)
        model = kmeans.fit(df_vector)
        
        predictions = model.transform(df_vector)
        
        # 聚类结果统计
        cluster_stats = predictions.groupBy('prediction').agg(
            F.count('*').alias('count'),
            F.mean('comment_count').alias('avg_comments')
        )
        
        logger.info("聚类结果:")
        cluster_stats.show()
        
        return predictions, model

    # ========== 并行数据挖掘 ==========
    def parallel_aggregation(self, df):
        """并行聚合分析"""
        logger.info("并行聚合分析...")
        
        # 多维度聚合
        result = df.groupBy('language').agg(
            F.count('*').alias('song_count'),
            F.sum('comment_count').alias('total_comments'),
            F.avg('comment_count').alias('avg_comments'),
            F.collect_list('song_name').alias('songs')
        )
        
        return result
    
    def window_analysis(self, df):
        """窗口函数分析"""
        from pyspark.sql.window import Window
        
        # 按语种排名
        window = Window.partitionBy('language').orderBy(F.desc('comment_count'))
        
        df_ranked = df.withColumn('rank', F.row_number().over(window))
        
        # 每个语种Top10
        top_songs = df_ranked.filter(F.col('rank') <= 10)
        
        logger.info("各语种评论数Top10:")
        top_songs.select('language', 'song_name', 'comment_count', 'rank').show(50)
        
        return top_songs
    
    # ========== 主分析流程 ==========
    def run_analysis(self, input_path, output_path):
        """运行完整Spark分析流程"""
        logger.info("=" * 60)
        logger.info("Spark并行分析开始")
        logger.info("=" * 60)
        
        # 1. 加载数据
        df = self.load_from_csv(input_path)
        logger.info(f"原始数据: {df.count()} 条")
        
        # 2. 并行清洗
        df_clean = self.parallel_clean(df)
        logger.info(f"清洗后: {df_clean.count()} 条")
        
        # 3. 并行统计
        stats = self.parallel_stats(df_clean)
        
        # 4. 相关性分析
        if 'hot_comments' in df_clean.columns:
            self.parallel_correlation(df_clean)
        
        # 5. 聚类分析
        self.parallel_clustering(df_clean)
        
        # 6. 窗口分析
        self.window_analysis(df_clean)
        
        # 7. 保存结果
        stats.write.mode("overwrite").csv(output_path, header=True)
        
        logger.info("Spark分析完成")
        
        return stats
    
    def stop(self):
        """停止Spark Session"""
        self.spark.stop()
        logger.info("Spark Session 已停止")


def main():
    analyzer = SparkAnalyzer()
    
    try:
        # 运行分析
        analyzer.run_analysis(
            '../data/processed/netease_songs_processed.csv',
            '../output/spark_results/'
        )
    finally:
        analyzer.stop()


if __name__ == "__main__":
    main()
