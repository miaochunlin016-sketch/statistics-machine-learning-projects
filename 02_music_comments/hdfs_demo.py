"""
HDFS操作演示脚本
模拟HDFS的基本操作（文件上传、下载、查询）
如果没有真实Hadoop环境，使用本地文件系统模拟
"""
import os
import shutil
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 模拟HDFS根目录
HDFS_ROOT = os.path.join(os.path.dirname(__file__), 'hdfs_simulation')


class HDFSSimulator:
    """HDFS模拟器 - 用本地文件系统模拟HDFS操作"""
    
    def __init__(self):
        self.hdfs_root = HDFS_ROOT
        os.makedirs(self.hdfs_root, exist_ok=True)
        logger.info(f"HDFS模拟器初始化，根目录: {self.hdfs_root}")
    
    def _get_full_path(self, hdfs_path):
        """将HDFS路径转换为本地路径"""
        # 去掉开头的/
        if hdfs_path.startswith('/'):
            hdfs_path = hdfs_path[1:]
        return os.path.join(self.hdfs_root, hdfs_path)
    
    # ========== 基本HDFS操作 ==========
    
    def mkdir(self, hdfs_path):
        """创建HDFS目录"""
        full_path = self._get_full_path(hdfs_path)
        os.makedirs(full_path, exist_ok=True)
        logger.info(f"[HDFS] 创建目录: {hdfs_path}")
        return True
    
    def put(self, local_path, hdfs_path):
        """上传文件到HDFS"""
        full_path = self._get_full_path(hdfs_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        shutil.copy2(local_path, full_path)
        logger.info(f"[HDFS] 上传文件: {local_path} -> {hdfs_path}")
        return True
    
    def get(self, hdfs_path, local_path):
        """从HDFS下载文件"""
        full_path = self._get_full_path(hdfs_path)
        shutil.copy2(full_path, local_path)
        logger.info(f"[HDFS] 下载文件: {hdfs_path} -> {local_path}")
        return True
    
    def ls(self, hdfs_path):
        """列出HDFS目录内容"""
        full_path = self._get_full_path(hdfs_path)
        if os.path.exists(full_path):
            files = os.listdir(full_path)
            logger.info(f"[HDFS] 目录 {hdfs_path} 内容: {files}")
            return files
        return []
    
    def rm(self, hdfs_path, recursive=False):
        """删除HDFS文件或目录"""
        full_path = self._get_full_path(hdfs_path)
        if os.path.isdir(full_path) and recursive:
            shutil.rmtree(full_path)
        elif os.path.isfile(full_path):
            os.remove(full_path)
        logger.info(f"[HDFS] 删除: {hdfs_path}")
        return True
    
    def cat(self, hdfs_path):
        """查看HDFS文件内容"""
        full_path = self._get_full_path(hdfs_path)
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return content
    
    # ========== Spark读写操作 ==========
    
    def spark_read(self, hdfs_path):
        """模拟Spark读取HDFS（使用Pandas）"""
        full_path = self._get_full_path(hdfs_path)
        df = pd.read_csv(full_path)
        logger.info(f"[Spark] 读取HDFS: {hdfs_path}, {len(df)}条记录")
        return df
    
    def spark_write(self, df, hdfs_path):
        """模拟Spark写入HDFS（使用Pandas）"""
        full_path = self._get_full_path(hdfs_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        df.to_csv(full_path, index=False)
        logger.info(f"[Spark] 写入HDFS: {hdfs_path}, {len(df)}条记录")
        return True


def demo_hdfs_operations():
    """演示HDFS基本操作"""
    print("=" * 60)
    print("HDFS操作演示（模拟环境）")
    print("=" * 60)
    
    hdfs = HDFSSimulator()
    
    # 1. 创建目录结构
    print("\n[步骤1] 创建HDFS目录结构")
    hdfs.mkdir('/netease_music/raw')
    hdfs.mkdir('/netease_music/processed')
    hdfs.mkdir('/netease_music/output')
    
    # 2. 上传原始数据到HDFS
    print("\n[步骤2] 上传数据到HDFS")
    hdfs.put('data/sample_data.csv', '/netease_music/raw/songs.csv')
    
    # 3. 列出目录内容
    print("\n[步骤3] 查询HDFS目录")
    files = hdfs.ls('/netease_music/raw')
    print(f"  /netease_music/raw 目录下的文件: {files}")
    
    # 4. 使用Spark读取数据
    print("\n[步骤4] Spark读取HDFS数据")
    df = hdfs.spark_read('/netease_music/raw/songs.csv')
    print(f"  读取到 {len(df)} 条记录")
    print(f"  字段: {list(df.columns)}")
    
    # 5. 数据处理后写回HDFS
    print("\n[步骤5] 处理数据并写回HDFS")
    # 简单处理：按语种统计
    result = df.groupby('language').agg({
        'comment_count': ['count', 'mean'],
        'play_count': 'sum'
    }).round(0)
    result.columns = ['歌曲数', '平均评论数', '总播放数']
    result = result.reset_index()
    
    hdfs.spark_write(result, '/netease_music/output/language_stats.csv')
    
    # 6. 从HDFS下载结果
    print("\n[步骤6] 从HDFS下载结果")
    hdfs.get('/netease_music/output/language_stats.csv', 'output/hdfs_result.csv')
    
    # 7. 查看结果
    print("\n[步骤7] 查看分析结果")
    print(result.to_string(index=False))
    
    print("\n" + "=" * 60)
    print("HDFS操作演示完成！")
    print("=" * 60)
    print(f"\nHDFS模拟目录: {HDFS_ROOT}")
    print("生成的文件:")
    print("  - hdfs_simulation/netease_music/raw/songs.csv")
    print("  - hdfs_simulation/netease_music/output/language_stats.csv")
    print("  - output/hdfs_result.csv")


if __name__ == "__main__":
    demo_hdfs_operations()
