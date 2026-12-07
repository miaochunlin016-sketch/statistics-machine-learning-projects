"""
HDFS操作模块
实现数据的HDFS存储和读取
"""
from hdfs import InsecureClient
from pyspark.sql import SparkSession
import pandas as pd
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HDFSManager:
    """HDFS数据管理器"""
    
    def __init__(self, hdfs_url='http://localhost:9870', user='hadoop'):
        """
        初始化HDFS连接
        :param hdfs_url: HDFS NameNode Web UI地址
        :param user: HDFS用户名
        """
        self.hdfs_url = hdfs_url
        self.user = user
        self.client = None
        self.spark = None
        
    def connect(self):
        """建立HDFS连接"""
        try:
            self.client = InsecureClient(self.hdfs_url, user=self.user)
            logger.info(f"HDFS连接成功: {self.hdfs_url}")
            return True
        except Exception as e:
            logger.error(f"HDFS连接失败: {e}")
            return False
    
    def init_spark(self):
        """初始化Spark Session用于HDFS操作"""
        self.spark = SparkSession.builder \
            .appName("HDFS_Operations") \
            .config("spark.hadoop.fs.defaultFS", "hdfs://localhost:9000") \
            .getOrCreate()
        logger.info("Spark Session已初始化")
    
    # ========== 基本HDFS操作 ==========
    
    def upload_file(self, local_path, hdfs_path):
        """上传文件到HDFS"""
        try:
            self.client.upload(hdfs_path, local_path, overwrite=True)
            logger.info(f"文件上传成功: {local_path} -> {hdfs_path}")
            return True
        except Exception as e:
            logger.error(f"文件上传失败: {e}")
            return False

    def download_file(self, hdfs_path, local_path):
        """从HDFS下载文件"""
        try:
            self.client.download(hdfs_path, local_path, overwrite=True)
            logger.info(f"文件下载成功: {hdfs_path} -> {local_path}")
            return True
        except Exception as e:
            logger.error(f"文件下载失败: {e}")
            return False
    
    def list_directory(self, hdfs_path):
        """列出HDFS目录内容"""
        try:
            files = self.client.list(hdfs_path)
            logger.info(f"目录 {hdfs_path} 内容: {files}")
            return files
        except Exception as e:
            logger.error(f"列出目录失败: {e}")
            return []
    
    def create_directory(self, hdfs_path):
        """创建HDFS目录"""
        try:
            self.client.makedirs(hdfs_path)
            logger.info(f"目录创建成功: {hdfs_path}")
            return True
        except Exception as e:
            logger.error(f"目录创建失败: {e}")
            return False
    
    def delete(self, hdfs_path, recursive=False):
        """删除HDFS文件或目录"""
        try:
            self.client.delete(hdfs_path, recursive=recursive)
            logger.info(f"删除成功: {hdfs_path}")
            return True
        except Exception as e:
            logger.error(f"删除失败: {e}")
            return False
    
    # ========== Spark读取HDFS ==========
    
    def spark_read_csv(self, hdfs_path):
        """使用Spark读取HDFS上的CSV文件"""
        if not self.spark:
            self.init_spark()
        
        df = self.spark.read.csv(hdfs_path, header=True, inferSchema=True)
        logger.info(f"Spark读取HDFS成功: {df.count()} 条记录")
        return df
    
    def spark_write_csv(self, df, hdfs_path):
        """使用Spark写入CSV到HDFS"""
        df.write.mode("overwrite").csv(hdfs_path, header=True)
        logger.info(f"Spark写入HDFS成功: {hdfs_path}")
    
    def spark_read_parquet(self, hdfs_path):
        """读取Parquet格式数据"""
        if not self.spark:
            self.init_spark()
        return self.spark.read.parquet(hdfs_path)
    
    def spark_write_parquet(self, df, hdfs_path):
        """写入Parquet格式数据"""
        df.write.mode("overwrite").parquet(hdfs_path)
        logger.info(f"Parquet写入成功: {hdfs_path}")


def demo_hdfs_operations():
    """HDFS操作演示"""
    hdfs = HDFSManager()
    
    if hdfs.connect():
        # 创建目录
        hdfs.create_directory('/netease_music/raw')
        hdfs.create_directory('/netease_music/processed')
        
        # 上传数据
        hdfs.upload_file('data/raw/netease_songs_raw.csv', '/netease_music/raw/songs.csv')
        
        # 列出目录
        hdfs.list_directory('/netease_music/raw')
        
        # Spark读取
        hdfs.init_spark()
        df = hdfs.spark_read_csv('hdfs://localhost:9000/netease_music/raw/songs.csv')
        df.show(5)


if __name__ == "__main__":
    demo_hdfs_operations()
