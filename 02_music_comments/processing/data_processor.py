"""
数据处理模块
包含数据清洗、转换、编码等功能
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler, MinMaxScaler
from sklearn.impute import SimpleImputer
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataProcessor:
    """数据处理器"""
    
    def __init__(self):
        self.label_encoders = {}
        self.scaler = StandardScaler()
        
    def load_data(self, filepath):
        """加载数据"""
        df = pd.read_csv(filepath)
        logger.info(f"加载数据: {len(df)} 条记录, {len(df.columns)} 个字段")
        return df
    
    # ========== 数据清洗 ==========
    
    def handle_missing_values(self, df):
        """处理缺失值"""
        logger.info("处理缺失值...")
        
        # 数值型字段用中位数填充
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if df[col].isnull().sum() > 0:
                median_val = df[col].median()
                df[col].fillna(median_val, inplace=True)
                logger.info(f"  {col}: 用中位数 {median_val} 填充")
        
        # 分类型字段用众数填充
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if df[col].isnull().sum() > 0:
                mode_val = df[col].mode()[0]
                df[col].fillna(mode_val, inplace=True)
                logger.info(f"  {col}: 用众数 '{mode_val}' 填充")
        
        return df
    
    def handle_outliers(self, df, columns, method='iqr'):
        """处理异常值"""
        logger.info("处理异常值...")
        
        for col in columns:
            if col not in df.columns:
                continue
                
            if method == 'iqr':
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower = Q1 - 1.5 * IQR
                upper = Q3 + 1.5 * IQR
                
                outliers = ((df[col] < lower) | (df[col] > upper)).sum()
                df[col] = df[col].clip(lower, upper)
                logger.info(f"  {col}: 处理 {outliers} 个异常值 (IQR方法)")
                
            elif method == 'zscore':
                mean = df[col].mean()
                std = df[col].std()
                df[col] = df[col].clip(mean - 3*std, mean + 3*std)
        
        return df
    
    def remove_duplicates(self, df, subset=None):
        """去除重复值"""
        before = len(df)
        df = df.drop_duplicates(subset=subset)
        after = len(df)
        logger.info(f"去重: 删除 {before - after} 条重复记录")
        return df
    
    # ========== 数据转换 ==========
    
    def convert_data_types(self, df):
        """数据类型转换"""
        logger.info("数据类型转换...")
        
        # 时间戳转日期
        if 'publish_date' in df.columns:
            df['publish_date'] = pd.to_datetime(df['publish_date'], unit='ms', errors='coerce')
            df['publish_year'] = df['publish_date'].dt.year
            df['publish_month'] = df['publish_date'].dt.month
        
        # 时长转分钟
        if 'duration' in df.columns:
            df['duration_min'] = df['duration'] / 60000
        
        return df
    
    def normalize_data(self, df, columns, method='minmax'):
        """数据标准化/归一化"""
        logger.info(f"数据归一化 ({method})...")
        
        if method == 'minmax':
            scaler = MinMaxScaler()
        else:
            scaler = StandardScaler()
        
        for col in columns:
            if col in df.columns:
                df[f'{col}_normalized'] = scaler.fit_transform(df[[col]])
        
        return df
    
    # ========== 编码处理 ==========
    
    def label_encode(self, df, columns):
        """标签编码"""
        logger.info("标签编码...")
        
        for col in columns:
            if col in df.columns:
                le = LabelEncoder()
                df[f'{col}_encoded'] = le.fit_transform(df[col].astype(str))
                self.label_encoders[col] = le
                logger.info(f"  {col}: {len(le.classes_)} 个类别")
        
        return df
    
    def one_hot_encode(self, df, columns):
        """独热编码"""
        logger.info("独热编码...")
        
        for col in columns:
            if col in df.columns:
                dummies = pd.get_dummies(df[col], prefix=col)
                df = pd.concat([df, dummies], axis=1)
                logger.info(f"  {col}: 生成 {len(dummies.columns)} 个特征")
        
        return df
    
    def ordinal_encode(self, df, column, order_map):
        """顺序编码"""
        df[f'{column}_ordinal'] = df[column].map(order_map)
        return df
    
    # ========== 特征工程 ==========
    
    def create_features(self, df):
        """创建新特征"""
        logger.info("特征工程...")
        
        # 评论率 = 评论数 / 播放数
        if 'comment_count' in df.columns and 'play_count' in df.columns:
            df['comment_rate'] = df['comment_count'] / (df['play_count'] + 1)
        
        # 热评比例
        if 'hot_comments' in df.columns and 'comment_count' in df.columns:
            df['hot_comment_ratio'] = df['hot_comments'] / (df['comment_count'] + 1)
        
        # 评论数分箱 - 调整分箱范围适应大数据
        if 'comment_count' in df.columns:
            df['comment_level'] = pd.cut(
                df['comment_count'],
                bins=[0, 1000000, 1500000, 2000000, 2500000, float('inf')],
                labels=['较少', '中等', '较多', '热门', '爆款']
            )
        
        # 点赞评论比
        if 'like_count' in df.columns and 'comment_count' in df.columns:
            df['like_comment_ratio'] = df['like_count'] / (df['comment_count'] + 1)
        
        return df
    
    def select_features(self, df, target_col, method='correlation', top_k=10):
        """特征选择"""
        logger.info(f"特征选择 (top {top_k})...")
        
        numeric_df = df.select_dtypes(include=[np.number])
        
        if method == 'correlation':
            correlations = numeric_df.corr()[target_col].abs().sort_values(ascending=False)
            selected = correlations.head(top_k + 1).index.tolist()
            selected.remove(target_col)
            logger.info(f"  选择特征: {selected}")
            return selected
        
        return numeric_df.columns.tolist()
    
    # ========== 数据集成 ==========
    
    def merge_datasets(self, df1, df2, on, how='inner'):
        """合并数据集"""
        merged = pd.merge(df1, df2, on=on, how=how)
        logger.info(f"数据合并: {len(df1)} + {len(df2)} -> {len(merged)}")
        return merged
    
    # ========== 主处理流程 ==========
    
    def process(self, input_path, output_path):
        """完整数据处理流程"""
        logger.info("=" * 50)
        logger.info("开始数据处理流程")
        logger.info("=" * 50)
        
        # 1. 加载数据
        df = self.load_data(input_path)
        
        # 2. 数据清洗
        df = self.remove_duplicates(df, subset=['song_id'])
        df = self.handle_missing_values(df)
        df = self.handle_outliers(df, ['comment_count', 'play_count', 'duration'])
        
        # 3. 数据转换
        df = self.convert_data_types(df)
        df = self.normalize_data(df, ['comment_count', 'duration'])
        
        # 4. 编码处理
        df = self.label_encode(df, ['language', 'artist'])
        df = self.one_hot_encode(df, ['language'])
        
        # 5. 特征工程
        df = self.create_features(df)
        
        # 6. 保存处理后的数据
        df.to_csv(output_path, index=False, encoding='utf-8-sig')
        logger.info(f"处理完成，保存到 {output_path}")
        
        # 输出数据概览
        logger.info("\n数据概览:")
        logger.info(f"  记录数: {len(df)}")
        logger.info(f"  字段数: {len(df.columns)}")
        logger.info(f"  语种分布:\n{df['language'].value_counts()}")
        
        return df


def main():
    processor = DataProcessor()
    df = processor.process(
        '../data/raw/netease_songs_raw.csv',
        '../data/processed/netease_songs_processed.csv'
    )


if __name__ == "__main__":
    main()
