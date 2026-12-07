"""
数据可视化模块
使用Pyecharts和Matplotlib生成10+图表
"""
import pandas as pd
import numpy as np
from pyecharts import options as opts
from pyecharts.charts import Bar, Pie, Line, Scatter, Boxplot, Radar, WordCloud
from pyecharts.charts import Funnel, HeatMap, Grid, Page
from pyecharts.globals import ThemeType
import matplotlib.pyplot as plt
import seaborn as sns

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False


class DataVisualizer:
    """数据可视化器"""
    
    def __init__(self, df):
        self.df = df
        self.output_dir = '../output/charts/'
        
    # ========== 图表1: 各语种歌曲数量柱状图 ==========
    def chart_language_count_bar(self):
        """各语种歌曲数量分布"""
        data = self.df['language'].value_counts()
        
        bar = (
            Bar(init_opts=opts.InitOpts(theme=ThemeType.LIGHT, width="900px"))
            .add_xaxis(data.index.tolist())
            .add_yaxis("歌曲数量", data.values.tolist(), color="#5470c6")
            .set_global_opts(
                title_opts=opts.TitleOpts(title="各语种歌曲数量分布"),
                xaxis_opts=opts.AxisOpts(name="语种"),
                yaxis_opts=opts.AxisOpts(name="数量"),
            )
        )
        return bar

    # ========== 图表2: 各语种平均评论数柱状图 ==========
    def chart_avg_comments_bar(self):
        """各语种平均评论数"""
        data = self.df.groupby('language')['comment_count'].mean().sort_values(ascending=False)
        
        bar = (
            Bar(init_opts=opts.InitOpts(theme=ThemeType.LIGHT, width="900px"))
            .add_xaxis(data.index.tolist())
            .add_yaxis("平均评论数", [round(v, 0) for v in data.values], color="#91cc75")
            .set_global_opts(
                title_opts=opts.TitleOpts(title="各语种歌曲平均评论数对比"),
                xaxis_opts=opts.AxisOpts(name="语种"),
                yaxis_opts=opts.AxisOpts(name="平均评论数"),
            )
        )
        return bar
    
    # ========== 图表3: 语种占比饼图 ==========
    def chart_language_pie(self):
        """语种分布饼图"""
        data = self.df['language'].value_counts()
        # 确保数据类型正确转换为Python原生类型
        data_pair = [(str(k), int(v)) for k, v in zip(data.index, data.values)]
        
        pie = (
            Pie(init_opts=opts.InitOpts(width="900px", height="500px"))
            .add(
                series_name="语种分布",
                data_pair=data_pair,
                radius=["40%", "70%"],
                center=["50%", "55%"],
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(title="歌曲语种分布", pos_left="center"),
                legend_opts=opts.LegendOpts(pos_top="5%", orient="horizontal"),
            )
            .set_series_opts(
                label_opts=opts.LabelOpts(formatter="{b}: {c} ({d}%)")
            )
        )
        return pie
    
    # ========== 图表4: 评论数分布箱线图 ==========
    def chart_comments_boxplot(self):
        """各语种评论数箱线图"""
        # 只选择数据量>=5的语种（箱线图需要至少5个数据点）
        language_counts = self.df['language'].value_counts()
        valid_languages = language_counts[language_counts >= 5].index.tolist()
        
        if len(valid_languages) == 0:
            return None
        
        data = []
        for lang in valid_languages:
            lang_data = self.df[self.df['language'] == lang]['comment_count'].tolist()
            if len(lang_data) >= 5:
                data.append(lang_data)
        
        if len(data) == 0:
            return None
        
        boxplot = Boxplot(init_opts=opts.InitOpts(width="900px"))
        boxplot.add_xaxis(valid_languages)
        boxplot.add_yaxis("评论数", boxplot.prepare_data(data))
        boxplot.set_global_opts(title_opts=opts.TitleOpts(title="各语种评论数分布箱线图"))
        return boxplot
    
    # ========== 图表5: 评论数与播放数散点图 ==========
    def chart_scatter_comments_plays(self):
        """评论数与播放数关系散点图"""
        if 'play_count' not in self.df.columns:
            return None
            
        scatter = (
            Scatter(init_opts=opts.InitOpts(width="900px"))
            .add_xaxis(self.df['play_count'].tolist())
            .add_yaxis("评论数", self.df['comment_count'].tolist())
            .set_global_opts(
                title_opts=opts.TitleOpts(title="播放数与评论数关系"),
                xaxis_opts=opts.AxisOpts(name="播放数", type_="value"),
                yaxis_opts=opts.AxisOpts(name="评论数"),
            )
        )
        return scatter

    # ========== 图表6: 评论数趋势折线图 ==========
    def chart_trend_line(self):
        """各语种评论数年度趋势"""
        if 'publish_year' not in self.df.columns:
            return None
        
        # 过滤掉无效年份
        df_valid = self.df[self.df['publish_year'].notna() & (self.df['publish_year'] > 1980)]
        
        if len(df_valid) == 0:
            return None
            
        trend = df_valid.groupby(['publish_year', 'language'])['comment_count'].mean().unstack()
        
        # 确保年份是整数列表
        years = [int(y) for y in trend.index.tolist()]
        
        line = Line(init_opts=opts.InitOpts(width="900px", height="500px"))
        line.add_xaxis(years)
        
        for lang in trend.columns:
            # 确保数据是Python原生类型
            values = [int(v) if pd.notna(v) else 0 for v in trend[lang].values]
            line.add_yaxis(
                series_name=str(lang), 
                y_axis=values, 
                is_smooth=True,
                symbol_size=8,
                label_opts=opts.LabelOpts(is_show=False),
            )
        
        line.set_global_opts(
            title_opts=opts.TitleOpts(title="各语种歌曲评论数年度趋势"),
            xaxis_opts=opts.AxisOpts(name="年份", type_="category"),
            yaxis_opts=opts.AxisOpts(name="平均评论数"),
            tooltip_opts=opts.TooltipOpts(trigger="axis"),
            legend_opts=opts.LegendOpts(pos_top="5%"),
        )
        return line
    
    # ========== 图表7: 热力图 ==========
    def chart_heatmap(self):
        """语种与评论等级热力图"""
        if 'comment_level' not in self.df.columns:
            return None
        
        # 过滤掉NaN值
        df_valid = self.df[self.df['comment_level'].notna()]
        
        if len(df_valid) == 0:
            return None
            
        cross = pd.crosstab(df_valid['language'], df_valid['comment_level'])
        
        # 转换为字符串列表
        x_data = [str(x) for x in cross.columns.tolist()]
        y_data = [str(y) for y in cross.index.tolist()]
        
        # 构建热力图数据，确保是Python原生类型
        value = []
        for i in range(len(x_data)):
            for j in range(len(y_data)):
                value.append([i, j, int(cross.iloc[j, i])])
        
        heatmap = (
            HeatMap(init_opts=opts.InitOpts(width="900px", height="500px"))
            .add_xaxis(x_data)
            .add_yaxis(
                series_name="数量",
                yaxis_data=y_data,
                value=value,
                label_opts=opts.LabelOpts(is_show=True, position="inside", color="#fff"),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(title="语种与评论等级分布热力图"),
                visualmap_opts=opts.VisualMapOpts(min_=0, max_=max(v[2] for v in value)),
                xaxis_opts=opts.AxisOpts(name="评论等级"),
                yaxis_opts=opts.AxisOpts(name="语种"),
            )
        )
        return heatmap
    
    # ========== 图表8: 雷达图 ==========
    def chart_radar(self):
        """各语种多维度对比雷达图"""
        metrics = ['comment_count', 'hot_comments', 'duration']
        available = [m for m in metrics if m in self.df.columns]
        
        if len(available) < 2:
            return None
        
        # 归一化数据
        radar_data = self.df.groupby('language')[available].mean()
        
        # 避免除零错误
        for col in available:
            col_range = radar_data[col].max() - radar_data[col].min()
            if col_range > 0:
                radar_data[col] = (radar_data[col] - radar_data[col].min()) / col_range
            else:
                radar_data[col] = 0.5
        
        # 指标名称映射
        name_map = {
            'comment_count': '评论数',
            'hot_comments': '热评数', 
            'duration': '时长'
        }
        
        schema = [
            opts.RadarIndicatorItem(name=name_map.get(col, col), max_=1) 
            for col in available
        ]
        
        radar = Radar(init_opts=opts.InitOpts(width="900px", height="500px"))
        radar.add_schema(schema=schema, shape="circle")
        
        colors = ["#5470c6", "#91cc75", "#fac858", "#ee6666", "#73c0de", "#3ba272"]
        
        for idx, lang in enumerate(radar_data.index[:5]):  # 最多5种语言
            # 确保数据是Python原生float类型
            values = [float(v) for v in radar_data.loc[lang].values]
            radar.add(
                series_name=str(lang),
                data=[values],
                color=colors[idx % len(colors)],
                areastyle_opts=opts.AreaStyleOpts(opacity=0.2),
                linestyle_opts=opts.LineStyleOpts(width=2),
            )
        
        radar.set_global_opts(
            title_opts=opts.TitleOpts(title="各语种多维度对比"),
            legend_opts=opts.LegendOpts(pos_bottom="5%"),
        )
        return radar
    
    # ========== 图表9: 漏斗图 ==========
    def chart_funnel(self):
        """评论数等级漏斗图"""
        if 'comment_level' not in self.df.columns:
            return None
        
        # 过滤NaN值
        df_valid = self.df[self.df['comment_level'].notna()]
        
        if len(df_valid) == 0:
            return None
            
        data = df_valid['comment_level'].value_counts()
        # 确保数据类型正确
        data_pair = [(str(k), int(v)) for k, v in zip(data.index, data.values)]
        
        funnel = (
            Funnel(init_opts=opts.InitOpts(width="900px", height="500px"))
            .add(
                series_name="评论等级",
                data_pair=data_pair,
                label_opts=opts.LabelOpts(position="inside", formatter="{b}: {c}"),
                gap=2,
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(title="歌曲评论数等级分布", pos_left="center"),
                legend_opts=opts.LegendOpts(pos_bottom="5%"),
            )
        )
        return funnel

    # ========== 图表10: 词云图 ==========
    def chart_wordcloud(self):
        """热门歌手词云"""
        artist_counts = self.df['artist'].value_counts().head(50)
        # 确保数据类型正确
        data = [(str(k), int(v * 100)) for k, v in zip(artist_counts.index, artist_counts.values)]
        
        wordcloud = (
            WordCloud(init_opts=opts.InitOpts(width="900px", height="500px"))
            .add(
                series_name="歌手",
                data_pair=data,
                word_size_range=[20, 100],
                shape="circle",
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(title="热门歌手词云", pos_left="center"),
                tooltip_opts=opts.TooltipOpts(is_show=True),
            )
        )
        return wordcloud
    
    # ========== Matplotlib图表 ==========
    def matplotlib_charts(self):
        """使用Matplotlib生成统计图表"""
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # 图1: 各语种评论数分布直方图
        ax1 = axes[0, 0]
        for lang in self.df['language'].unique():
            data = self.df[self.df['language'] == lang]['comment_count']
            ax1.hist(data, bins=30, alpha=0.5, label=lang)
        ax1.set_xlabel('评论数')
        ax1.set_ylabel('频数')
        ax1.set_title('各语种评论数分布')
        ax1.legend()
        
        # 图2: 箱线图
        ax2 = axes[0, 1]
        self.df.boxplot(column='comment_count', by='language', ax=ax2)
        ax2.set_xlabel('语种')
        ax2.set_ylabel('评论数')
        ax2.set_title('各语种评论数箱线图')
        
        # 图3: 小提琴图
        ax3 = axes[1, 0]
        languages = self.df['language'].unique()
        data_violin = [self.df[self.df['language'] == l]['comment_count'].values for l in languages]
        ax3.violinplot(data_violin)
        ax3.set_xticks(range(1, len(languages) + 1))
        ax3.set_xticklabels(languages)
        ax3.set_ylabel('评论数')
        ax3.set_title('各语种评论数小提琴图')
        
        # 图4: 相关性热力图
        ax4 = axes[1, 1]
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns[:6]
        corr = self.df[numeric_cols].corr()
        sns.heatmap(corr, annot=True, cmap='coolwarm', ax=ax4, fmt='.2f')
        ax4.set_title('变量相关性热力图')
        
        plt.tight_layout()
        plt.savefig(f'{self.output_dir}matplotlib_charts.png', dpi=150, bbox_inches='tight')
        plt.close()
        
        return f'{self.output_dir}matplotlib_charts.png'
    
    # ========== 生成所有图表 ==========
    def generate_all_charts(self):
        """生成所有图表并保存"""
        import os
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 使用DraggablePageLayout让图表垂直排列显示
        page = Page(layout=Page.DraggablePageLayout)
        
        charts = [
            ("1. 各语种歌曲数量柱状图", self.chart_language_count_bar()),
            ("2. 各语种平均评论数柱状图", self.chart_avg_comments_bar()),
            ("3. 语种分布饼图", self.chart_language_pie()),
            ("4. 评论数分布箱线图", self.chart_comments_boxplot()),
            ("5. 播放数与评论数散点图", self.chart_scatter_comments_plays()),
            ("6. 评论数年度趋势折线图", self.chart_trend_line()),
            ("7. 语种与评论等级热力图", self.chart_heatmap()),
            ("8. 多维度对比雷达图", self.chart_radar()),
            ("9. 评论等级漏斗图", self.chart_funnel()),
            ("10. 热门歌手词云", self.chart_wordcloud()),
        ]
        
        for name, chart in charts:
            if chart:
                page.add(chart)
        
        # 保存Pyecharts图表
        page.render(f'{self.output_dir}all_charts.html')
        
        # 同时单独保存每个图表
        for i, (name, chart) in enumerate(charts, 1):
            if chart:
                chart.render(f'{self.output_dir}chart_{i}.html')
        
        # 生成Matplotlib图表
        self.matplotlib_charts()
        
        print(f"图表已保存到 {self.output_dir}")
        print(f"共生成 {sum(1 for _, c in charts if c)} 个Pyecharts图表 + 1个Matplotlib图表")
        return page


def main():
    df = pd.read_csv('../data/processed/netease_songs_processed.csv')
    visualizer = DataVisualizer(df)
    visualizer.generate_all_charts()


if __name__ == "__main__":
    main()
