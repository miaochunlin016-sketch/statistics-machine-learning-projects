"""
数据分析模块
包含统计分析、数据挖掘、计量分析等功能
"""
import pandas as pd
import numpy as np
from scipy import stats
from scipy.stats import chi2_contingency, f_oneway, pearsonr, spearmanr
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_squared_error
import warnings
warnings.filterwarnings('ignore')

import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataAnalyzer:
    """数据分析器"""
    
    def __init__(self, df):
        self.df = df
        self.results = {}
        
    # ========== 描述性统计分析 ==========
    
    def descriptive_stats(self):
        """描述性统计"""
        logger.info("=" * 50)
        logger.info("描述性统计分析")
        logger.info("=" * 50)
        
        # 整体统计
        stats_df = self.df.describe()
        
        # 按语种分组统计
        language_stats = self.df.groupby('language').agg({
            'comment_count': ['count', 'mean', 'median', 'std', 'min', 'max'],
            'hot_comments': ['mean', 'sum'],
        }).round(2)
        
        logger.info("\n各语种评论数统计:")
        logger.info(language_stats)
        
        self.results['descriptive'] = {
            'overall': stats_df,
            'by_language': language_stats
        }
        
        return language_stats
    
    def distribution_analysis(self):
        """分布分析"""
        logger.info("\n分布分析:")
        
        # 评论数分布特征
        comment_data = self.df['comment_count']
        
        distribution = {
            '均值': comment_data.mean(),
            '中位数': comment_data.median(),
            '众数': comment_data.mode()[0],
            '标准差': comment_data.std(),
            '偏度': comment_data.skew(),
            '峰度': comment_data.kurtosis(),
            '变异系数': comment_data.std() / comment_data.mean()
        }
        
        logger.info(f"  评论数分布: {distribution}")
        
        # 正态性检验
        _, p_value = stats.normaltest(comment_data.dropna())
        logger.info(f"  正态性检验 p-value: {p_value:.4f}")
        
        self.results['distribution'] = distribution
        return distribution
    
    # ========== 相关性分析 ==========
    
    def correlation_analysis(self):
        """相关性分析"""
        logger.info("\n" + "=" * 50)
        logger.info("相关性分析")
        logger.info("=" * 50)
        
        # Pearson相关系数
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        corr_matrix = self.df[numeric_cols].corr()
        
        # 评论数与其他变量的相关性
        if 'comment_count' in corr_matrix.columns:
            comment_corr = corr_matrix['comment_count'].sort_values(ascending=False)
            logger.info("\n评论数与各变量相关性:")
            logger.info(comment_corr)
        
        # 语种编码与评论数的相关性
        if 'language_encoded' in self.df.columns:
            r, p = pearsonr(self.df['language_encoded'], self.df['comment_count'])
            logger.info(f"\n语种与评论数 Pearson相关: r={r:.4f}, p={p:.4f}")
            
            # Spearman秩相关
            rho, p_spearman = spearmanr(self.df['language_encoded'], self.df['comment_count'])
            logger.info(f"语种与评论数 Spearman相关: rho={rho:.4f}, p={p_spearman:.4f}")
        
        self.results['correlation'] = corr_matrix
        return corr_matrix
    
    # ========== 假设检验 ==========
    
    def hypothesis_testing(self):
        """假设检验"""
        logger.info("\n" + "=" * 50)
        logger.info("假设检验")
        logger.info("=" * 50)
        
        # 1. 单因素方差分析 (ANOVA)
        # H0: 不同语种的评论数均值相等
        groups = [group['comment_count'].values for name, group in self.df.groupby('language')]
        f_stat, p_value = f_oneway(*groups)
        
        logger.info(f"\n单因素方差分析 (ANOVA):")
        logger.info(f"  F统计量: {f_stat:.4f}")
        logger.info(f"  p-value: {p_value:.6f}")
        logger.info(f"  结论: {'拒绝H0，不同语种评论数存在显著差异' if p_value < 0.05 else '接受H0，无显著差异'}")
        
        # 2. 卡方检验
        # 语种与评论等级的独立性检验
        if 'comment_level' in self.df.columns:
            contingency = pd.crosstab(self.df['language'], self.df['comment_level'])
            chi2, p_chi, dof, expected = chi2_contingency(contingency)
            
            logger.info(f"\n卡方独立性检验:")
            logger.info(f"  卡方值: {chi2:.4f}")
            logger.info(f"  p-value: {p_chi:.6f}")
            logger.info(f"  自由度: {dof}")
            logger.info(f"  结论: {'语种与评论等级不独立' if p_chi < 0.05 else '语种与评论等级独立'}")
        
        # 3. 两独立样本t检验
        chinese = self.df[self.df['language'] == '华语']['comment_count']
        english = self.df[self.df['language'] == '英语']['comment_count']
        
        if len(chinese) > 0 and len(english) > 0:
            t_stat, p_t = stats.ttest_ind(chinese, english)
            logger.info(f"\n华语vs英语 t检验:")
            logger.info(f"  t统计量: {t_stat:.4f}")
            logger.info(f"  p-value: {p_t:.6f}")
        
        self.results['hypothesis'] = {
            'anova': {'f_stat': f_stat, 'p_value': p_value},
        }
        
        return self.results['hypothesis']
    
    # ========== 数据挖掘 ==========
    
    def clustering_analysis(self, n_clusters=5):
        """聚类分析"""
        logger.info("\n" + "=" * 50)
        logger.info("聚类分析")
        logger.info("=" * 50)
        
        # 选择特征
        features = ['comment_count', 'hot_comments', 'duration']
        available_features = [f for f in features if f in self.df.columns]
        
        if len(available_features) < 2:
            logger.warning("特征不足，跳过聚类分析")
            return None
        
        X = self.df[available_features].dropna()
        
        # 标准化
        from sklearn.preprocessing import StandardScaler
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # K-Means聚类
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        clusters = kmeans.fit_predict(X_scaled)
        
        self.df.loc[X.index, 'cluster'] = clusters
        
        # 各聚类特征
        cluster_stats = self.df.groupby('cluster')[available_features].mean()
        logger.info(f"\n聚类中心特征:\n{cluster_stats}")
        
        # 各聚类的语种分布
        cluster_language = pd.crosstab(self.df['cluster'], self.df['language'], normalize='index')
        logger.info(f"\n各聚类语种分布:\n{cluster_language}")
        
        self.results['clustering'] = {
            'centers': cluster_stats,
            'language_dist': cluster_language
        }
        
        return cluster_stats
    
    def regression_analysis(self):
        """回归分析"""
        logger.info("\n" + "=" * 50)
        logger.info("回归分析")
        logger.info("=" * 50)
        
        # 准备数据
        feature_cols = ['language_encoded', 'duration', 'hot_comments']
        available_cols = [c for c in feature_cols if c in self.df.columns]
        
        if len(available_cols) == 0:
            logger.warning("无可用特征，跳过回归分析")
            return None
        
        df_clean = self.df[available_cols + ['comment_count']].dropna()
        X = df_clean[available_cols]
        y = df_clean['comment_count']
        
        # 划分训练测试集
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # 1. 线性回归
        lr = LinearRegression()
        lr.fit(X_train, y_train)
        y_pred_lr = lr.predict(X_test)
        
        r2_lr = r2_score(y_test, y_pred_lr)
        rmse_lr = np.sqrt(mean_squared_error(y_test, y_pred_lr))
        
        logger.info(f"\n线性回归:")
        logger.info(f"  R² = {r2_lr:.4f}")
        logger.info(f"  RMSE = {rmse_lr:.2f}")
        logger.info(f"  系数: {dict(zip(available_cols, lr.coef_))}")
        
        # 2. 随机森林回归
        rf = RandomForestRegressor(n_estimators=100, random_state=42)
        rf.fit(X_train, y_train)
        y_pred_rf = rf.predict(X_test)
        
        r2_rf = r2_score(y_test, y_pred_rf)
        rmse_rf = np.sqrt(mean_squared_error(y_test, y_pred_rf))
        
        logger.info(f"\n随机森林回归:")
        logger.info(f"  R² = {r2_rf:.4f}")
        logger.info(f"  RMSE = {rmse_rf:.2f}")
        logger.info(f"  特征重要性: {dict(zip(available_cols, rf.feature_importances_))}")
        
        self.results['regression'] = {
            'linear': {'r2': r2_lr, 'rmse': rmse_lr, 'coef': lr.coef_},
            'random_forest': {'r2': r2_rf, 'rmse': rmse_rf, 'importance': rf.feature_importances_}
        }
        
        return self.results['regression']
    
    # ========== 综合分析 ==========
    
    def run_full_analysis(self):
        """运行完整分析流程"""
        logger.info("\n" + "=" * 60)
        logger.info("网易云音乐评论数量与歌曲语种关系 - 完整分析")
        logger.info("=" * 60)
        
        # 1. 描述性统计
        self.descriptive_stats()
        self.distribution_analysis()
        
        # 2. 相关性分析
        self.correlation_analysis()
        
        # 3. 假设检验
        self.hypothesis_testing()
        
        # 4. 聚类分析
        self.clustering_analysis()
        
        # 5. 回归分析
        self.regression_analysis()
        
        return self.results
    
    def generate_conclusions(self):
        """生成分析结论"""
        logger.info("\n" + "=" * 60)
        logger.info("分析结论")
        logger.info("=" * 60)
        
        # 各语种平均评论数排名
        avg_comments = self.df.groupby('language')['comment_count'].mean().sort_values(ascending=False)
        
        conclusions = []
        conclusions.append(f"1. 评论数最高的语种: {avg_comments.index[0]} (平均 {avg_comments.iloc[0]:.0f} 条)")
        conclusions.append(f"2. 评论数最低的语种: {avg_comments.index[-1]} (平均 {avg_comments.iloc[-1]:.0f} 条)")
        
        if 'hypothesis' in self.results:
            p_val = self.results['hypothesis']['anova']['p_value']
            if p_val < 0.05:
                conclusions.append(f"3. 统计检验表明不同语种歌曲的评论数存在显著差异 (p={p_val:.4f})")
            else:
                conclusions.append(f"3. 统计检验表明不同语种歌曲的评论数无显著差异 (p={p_val:.4f})")
        
        for c in conclusions:
            logger.info(c)
        
        return conclusions


def main():
    # 加载处理后的数据
    df = pd.read_csv('../data/processed/netease_songs_processed.csv')
    
    # 创建分析器
    analyzer = DataAnalyzer(df)
    
    # 运行完整分析
    results = analyzer.run_full_analysis()
    
    # 生成结论
    conclusions = analyzer.generate_conclusions()


if __name__ == "__main__":
    main()
