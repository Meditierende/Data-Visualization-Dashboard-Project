import pandas as pd
from pyecharts import options as opts
from pyecharts.charts import Bar, Pie, Line, WordCloud, Timeline
from pyecharts.globals import ThemeType
from pyecharts.charts import Geo
import re
from collections import Counter
import os

script_dir = os.path.dirname(os.path.abspath(__file__))

os.chdir(script_dir)

df = pd.read_excel("招聘数据_简化.xlsx")

TECH_COLORS = ["#00F5FF", "#00FF7F", "#FFD700", "#FF6B6B", "#9D4BFF", "#FF8C00", "#00CED1", "#FF1493", "#32CD32", "#1E90FF"]

UNIFIED_TOOLTIP_OPTS = opts.TooltipOpts(
    trigger="item",
    background_color="rgba(0,0,0,0.8)",
    border_color="#444",
    textstyle_opts=opts.TextStyleOpts(color="#FFFFFF", font_size=20)
)

def analyze_recruitment_data():
    total_positions = len(df)
    total_cities = len(df['城市'].unique())
    total_positions_types = len(df['职位名称'].unique())
    total_companies = len(df['公司简称'].unique())

    analysis_result = {
        'basic_stats': {
            'total_positions': total_positions,
            'total_cities': total_cities,
            'total_positions_types': total_positions_types,
            'total_companies': total_companies
        },
    }
    
    return analysis_result

def create_education_pie_chart():
    positions = df['职位名称'].unique()
    tl = Timeline(
        init_opts=opts.InitOpts(
            width="100%", 
            height="100%", 
            theme=ThemeType.DARK,
            bg_color="rgba(0,0,0,0)"
        )
    )
    for position in positions[:8]:
        position_data = df[df['职位名称'] == position]
        
        if len(position_data) == 0:
            continue
        education_counts = position_data['教育要求'].value_counts()
        pie_data = []
        total_count = 0
        for edu, count in education_counts.items():
            pie_data.append([edu, int(count)])
            total_count += int(count)
        pie = (
            Pie(init_opts=opts.InitOpts(
                bg_color="rgba(0,0,0,0)",
                theme=ThemeType.DARK
                ))
            .add(
                series_name="教育要求",
                data_pair=pie_data,
                radius=["30%", "65%"],
                center=["50%", "55%"],
                label_opts=opts.LabelOpts(
                    formatter="{d}%",
                    color="#FFFFFF",
                    font_size=20,
                    font_weight="bold"
                ),
                tooltip_opts=UNIFIED_TOOLTIP_OPTS
            )
            .set_global_opts(
                legend_opts=opts.LegendOpts(
                    orient="horizontal",
                    pos_left="right",
                    pos_top="10px",
                    textstyle_opts=opts.TextStyleOpts(
                        color="#FFFFFF",
                        font_size=20
                    ),
                    item_width=12,
                    item_height=8,
                    item_gap=5
                ),
                tooltip_opts=UNIFIED_TOOLTIP_OPTS
            )
            .set_colors(TECH_COLORS)
        )
        tl.add(pie, position)
    tl.add_schema(
        orient="vertical",
        is_auto_play=True,
        is_loop_play=True,
        play_interval=3000,
        pos_left="10px",
        pos_top="center",
        height="80%",
        label_opts=opts.LabelOpts(is_show=False)
    )
    return tl

def create_position_experience_stacked_bar():
    position_exp_data = df.groupby(['职位名称', '工作年限要求']).size().unstack(fill_value=0)
    experience_levels = position_exp_data.columns.tolist()
    positions = position_exp_data.index.tolist()
    position_short_names = {
        '数据分析师': '数分',
        '金融数据分析师': '金融数分', 
        '商业数据分析': '商业数分',
        '其他数据分析师': '其他数分',
    }
    shortened_positions = [position_short_names.get(pos, pos) for pos in positions]
    bar = (
        Bar(init_opts=opts.InitOpts(
            width="100%", 
            height="100%", 
            theme=ThemeType.DARK,
            bg_color="rgba(0,0,0,0)"
        ))
        .add_xaxis(shortened_positions)
        .set_global_opts(
            legend_opts=opts.LegendOpts(
                pos_top="20px",
                textstyle_opts=opts.TextStyleOpts(color="#FFFFFF", font_size=20),
                item_width=12,
                item_height=8
            ),
            xaxis_opts=opts.AxisOpts(
                axislabel_opts=opts.LabelOpts(
                    rotate=45, 
                    color="#FFFFFF",
                    font_size=15,
                    margin=8
                ),
                axistick_opts=opts.AxisTickOpts(is_align_with_label=True),
                splitline_opts=opts.SplitLineOpts(is_show=False)
            ),
            yaxis_opts=opts.AxisOpts(
                axislabel_opts=opts.LabelOpts(
                    color="#FFFFFF",
                    font_size=12
                ),
                splitline_opts=opts.SplitLineOpts(
                    is_show=True,
                    linestyle_opts=opts.LineStyleOpts(color="#333", opacity=0.5)
                )
            ),
            datazoom_opts=[
                opts.DataZoomOpts(
                    type_="inside",
                    xaxis_index=[0],
                    range_start=0,
                    range_end=100
                ),
                opts.DataZoomOpts(
                    type_="slider",
                    xaxis_index=[0],
                    pos_bottom="5%",
                    range_start=0,
                    range_end=100
                )
            ],
            tooltip_opts=UNIFIED_TOOLTIP_OPTS
        )
    )
    for i, exp_level in enumerate(experience_levels):
        data = position_exp_data[exp_level].tolist()
        bar.add_yaxis(
            series_name=f"{exp_level}",
            y_axis=data,
            stack="stack",
            color=TECH_COLORS[i % len(TECH_COLORS)],
            label_opts=opts.LabelOpts(is_show=False),
            itemstyle_opts=opts.ItemStyleOpts(
                border_width=1,
                border_color="#333"
            ),
            tooltip_opts=UNIFIED_TOOLTIP_OPTS
        )
    bar.reversal_axis()
    return bar

def create_geo_bubble_map():
    city_counts = df['城市'].value_counts()
    filtered_city_counts = city_counts[city_counts.index != '其他']
    other_city_count = city_counts.get('其他', 0)
    custom_tooltip_opts = opts.TooltipOpts(
        trigger="item",
        background_color="rgba(0,0,0,0.8)",
        border_color="#444",
        textstyle_opts=opts.TextStyleOpts(color="#FFFFFF", font_size=20),
        formatter="{b}坐标: \n{c}个职位" 
    )
    geo = (
        Geo(init_opts=opts.InitOpts(
            width="100%", 
            height="100%", 
            theme=ThemeType.DARK,
            bg_color="rgba(0,0,0,0)"
        ))
        .add_schema(
            maptype="china",
            itemstyle_opts=opts.ItemStyleOpts(
                color="rgba(0, 66, 150, 0.4)",
                border_color="#ffffff",
                border_width=1.5
            ),
            emphasis_itemstyle_opts=opts.ItemStyleOpts(
                color="rgba(255, 204, 51, 0.9)"
            )
        )
    )
    for i, (city, count) in enumerate(filtered_city_counts.items()):
        geo.add(
            series_name=city,
            data_pair=[[city, count]],
            type_="effectScatter",
            symbol_size=12,
            effect_opts=opts.EffectOpts(
                scale=2.5,
                brush_type="fill"
            ),
            label_opts=opts.LabelOpts(is_show=False),
            tooltip_opts=custom_tooltip_opts,
            itemstyle_opts=opts.ItemStyleOpts(
                color="#00F5FF",
                border_color="#FFF",
                border_width=1,
                opacity=0.8
            )
        )
    geo.set_global_opts(
        legend_opts=opts.LegendOpts(is_show=False),
        tooltip_opts=custom_tooltip_opts,
        title_opts=opts.TitleOpts(
            title="",
            subtitle=f"注: 其他城市另有 {other_city_count} 个职位",
            title_textstyle_opts=opts.TextStyleOpts(
                color="#FFFFFF", 
                font_size=23,
                font_weight="bold"
            ),
            subtitle_textstyle_opts=opts.TextStyleOpts(
                color="#FF6B6B",
                font_size=23
            ),
            pos_left="left",
            pos_top="10px"
        )
    )
    return geo

def create_salary_by_position_city():
    salary_data = df.groupby(['职位名称', '城市'])['平均薪水'].mean().unstack(fill_value=0)
    positions = df['职位名称'].unique().tolist()
    cities = df['城市'].unique().tolist()
    filtered_data = salary_data.loc[positions, cities]
    bar = (
        Bar(init_opts=opts.InitOpts(
            width="100%", 
            height="100%",
            theme=ThemeType.DARK,
            bg_color="rgba(0,0,0,0)"
        ))
        .add_xaxis(positions)
        .set_global_opts(
            legend_opts=opts.LegendOpts(
                textstyle_opts=opts.TextStyleOpts(color="#FFFFFF", font_size=20),
                pos_top="10px",
                pos_right="5%",
                item_width=12,
                item_height=8,
                legend_icon="circle"
            ),
            xaxis_opts=opts.AxisOpts(
                axislabel_opts=opts.LabelOpts(
                    rotate=30, 
                    color="#FFFFFF",
                    font_size=15,
                    margin=5
                ),
                axistick_opts=opts.AxisTickOpts(is_align_with_label=True),
                splitline_opts=opts.SplitLineOpts(is_show=False)
            ),
            yaxis_opts=opts.AxisOpts(
                axislabel_opts=opts.LabelOpts(
                    color="#FFFFFF",
                    font_size=20
                ),
                name="薪水 (k)",
                name_textstyle_opts=opts.TextStyleOpts(
                    color="#FFFFFF",
                    font_size=15,
                    font_weight="bold"
                ),
                splitline_opts=opts.SplitLineOpts(
                    is_show=True,
                    linestyle_opts=opts.LineStyleOpts(
                        color="rgba(255,255,255,0.1)",
                        type_="dashed"
                    )
                )
            ),
            tooltip_opts=UNIFIED_TOOLTIP_OPTS
        )
    )
    for i, city in enumerate(cities):
        city_salaries = filtered_data[city].round(2).tolist()
        bar.add_yaxis(
            series_name=city,
            y_axis=city_salaries,
            color=TECH_COLORS[i % len(TECH_COLORS)],
            label_opts=opts.LabelOpts(is_show=False),
            itemstyle_opts=opts.ItemStyleOpts(
                border_width=0.5,
                border_color="rgba(255,255,255,0.3)"
            ),
            tooltip_opts=UNIFIED_TOOLTIP_OPTS
        )
    return bar

def create_salary_by_education_line():
    education_salary = df.groupby('教育要求').agg({
        '最低薪水': 'mean',
        '最高薪水': 'mean',
        '平均薪水': 'mean'
    }).round(2)
    education_levels = education_salary.index.tolist()
    line = (
        Line(init_opts=opts.InitOpts(
            width="100%", 
            height="100%",
            theme=ThemeType.DARK,
            bg_color="rgba(0,0,0,0)"
        ))
        .add_xaxis(education_levels)
        .add_yaxis(
            series_name="平均最低薪水",
            y_axis=education_salary['最低薪水'].tolist(),
            is_smooth=True,
            linestyle_opts=opts.LineStyleOpts(width=3),
            symbol="circle",
            symbol_size=6,
            color="#00F5FF",
            label_opts=opts.LabelOpts(is_show=False),
            tooltip_opts=UNIFIED_TOOLTIP_OPTS
        )
        .add_yaxis(
            series_name="平均最高薪水",
            y_axis=education_salary['最高薪水'].tolist(),
            is_smooth=True,
            linestyle_opts=opts.LineStyleOpts(width=3),
            symbol="circle",
            symbol_size=6,
            color="#FF6B6B",
            label_opts=opts.LabelOpts(is_show=False),
            tooltip_opts=UNIFIED_TOOLTIP_OPTS
        )
        .add_yaxis(
            series_name="平均薪水",
            y_axis=education_salary['平均薪水'].tolist(),
            is_smooth=True,
            linestyle_opts=opts.LineStyleOpts(width=3),
            symbol="circle",
            symbol_size=6,
            color="#FFD700",
            label_opts=opts.LabelOpts(is_show=False),
            tooltip_opts=UNIFIED_TOOLTIP_OPTS
        )
        .set_global_opts(
            legend_opts=opts.LegendOpts(
                textstyle_opts=opts.TextStyleOpts(color="#FFFFFF", font_size=20),
                pos_top="10px",
                pos_right="5%",
                item_width=12,
                item_height=8,
                legend_icon="circle"
            ),
            xaxis_opts=opts.AxisOpts(
                axislabel_opts=opts.LabelOpts(
                    color="#FFFFFF",
                    font_size=20
                ),
                axistick_opts=opts.AxisTickOpts(is_align_with_label=True),
                splitline_opts=opts.SplitLineOpts(is_show=False)
            ),
            yaxis_opts=opts.AxisOpts(
                axislabel_opts=opts.LabelOpts(
                    color="#FFFFFF",
                    font_size=15
                ),
                name="薪水 (k)",
                name_textstyle_opts=opts.TextStyleOpts(
                    color="#FFFFFF",
                    font_size=18,
                    font_weight="bold"
                ),
                splitline_opts=opts.SplitLineOpts(
                    is_show=True,
                    linestyle_opts=opts.LineStyleOpts(
                        color="rgba(255,255,255,0.1)",
                        type_="dashed"
                    )
                )
            ),
            tooltip_opts=UNIFIED_TOOLTIP_OPTS
        )
    )
    return line

def create_benefits_wordcloud():
    benefits_list = []
    for benefit in df['职位福利'].dropna():
        if isinstance(benefit, str):
            cleaned_text = re.sub(r'[,，、;；]', ' ', benefit)
            words = cleaned_text.split()
            for word in words:
                if (2 <= len(word) <= 10 and 
                    not word.isdigit() and 
                    not re.match(r'^\d+[kK]$', word)):
                    benefits_list.append(word.strip())
    word_freq = Counter(benefits_list)
    wordcloud_data = []
    for word, freq in word_freq.most_common(50):
        wordcloud_data.append((word, freq))
    wordcloud = (
        WordCloud(init_opts=opts.InitOpts(
            width="100%", 
            height="100%",
            theme=ThemeType.DARK,
            bg_color="rgba(0,0,0,0)"
        ))
        .add(
            series_name="",
            data_pair=wordcloud_data,
            word_size_range=[12, 60],
            shape="circle",
            rotate_step=90,
            tooltip_opts=UNIFIED_TOOLTIP_OPTS,
            textstyle_opts=opts.TextStyleOpts(
                color=lambda params: TECH_COLORS[params.data_index % len(TECH_COLORS)])
        )
        .set_global_opts(
            tooltip_opts=UNIFIED_TOOLTIP_OPTS
        )
    )
    return wordcloud

def create_fixed_dashboard():
    education_chart = create_education_pie_chart()
    experience_chart = create_position_experience_stacked_bar()
    geo_chart = create_geo_bubble_map()
    salary_chart = create_salary_by_position_city()
    salary_line_chart = create_salary_by_education_line()
    wordcloud_chart = create_benefits_wordcloud()

    education_html = education_chart.render_embed()
    experience_html = experience_chart.render_embed()
    geo_html = geo_chart.render_embed()
    salary_html = salary_chart.render_embed()
    salary_line_html = salary_line_chart.render_embed()
    wordcloud_html = wordcloud_chart.render_embed()

    analysis = analyze_recruitment_data()
    html_template = f'''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>数据可视化分析平台</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: "Microsoft YaHei", sans-serif;
        }}
        
        body {{
            background: url('1.jpg') no-repeat center center fixed;
            background-size: cover;
            color: #fff;
            overflow-x: hidden;
            padding: 20px;
            min-height: 100vh;
        }}
        
        .dashboard {{
            width: 1880px;
            height: 1040px;
            margin: 0 auto;
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            grid-template-rows: 100px 1fr 1fr 1fr;
            gap: 15px;
            grid-template-areas:
                "header header header"
                "chart6 map chart4" 
                "chart2 map chart5"
                "chart3 map chart1"; 
        }}
        
        .header {{
            grid-area: header;
            background: rgba(11, 23, 89, 0.8);
            border: 1px solid #0c2b97;
            border-radius: 8px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0 30px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
        }}
        
        .header h1 {{
            font-size: 40px;
            font-weight: bold;
            letter-spacing: 2px;
            background: linear-gradient(90deg, #4fc3f7, #29b6f6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
        }}
        
        .time-display {{
            font-size: 22px;
            color: #bbdefb;
            letter-spacing: 1px;
            font-weight: 500;
        }}
        
        .chart {{
            background: rgba(11, 23, 89, 0.6);
            border: 1px solid #0c2b97;
            border-radius: 8px;
            padding: 15px;
            display: flex;
            flex-direction: column;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
            overflow: hidden;
        }}
        
        .chart-title {{
            font-size: 28px;
            margin-bottom: 10px;
            color: #bbdefb;
            text-align: left;
            font-weight: 600;
            padding-left: 5px;
        }}
        
        .chart-content {{
            flex: 1;
            background: rgba(13, 33, 124, 0);
            border-radius: 6px;
            display: flex;
            justify-content: center;
            align-items: center;
            position: relative;
            overflow: hidden;
        }}
        
        .chart-content::before {{
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, #2962ff, #00b0ff);
        }}
        
        .map-container {{
            grid-area: map;
            background: rgba(11, 23, 89, 0);
            border: 1px solid #0c2b97;
            border-radius: 8px;
            padding: 15px;
            display: flex;
            flex-direction: column;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        }}
        
        .map-title {{
            font-size: 28px;
            margin-bottom: 10px;
            color: #bbdefb;
            text-align: left;
            font-weight: 600;
            padding-left: 5px;
        }}
        
        .map-content {{
            flex: 1;
            background: rgba(13, 33, 124, 0.3);
            border-radius: 6px;
            display: flex;
            justify-content: center;
            align-items: center;
            position: relative;
            overflow: hidden;
        }}
        
        .map-content::before {{
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, #ff6d00, #ffab00);
        }}
        
        .chart-1 {{ grid-area: chart1; }}  
        .chart-2 {{ grid-area: chart2; }}
        .chart-3 {{ grid-area: chart3; }}
        .chart-4 {{ grid-area: chart4; }}
        .chart-5 {{ grid-area: chart5; }}
        .chart-6 {{ grid-area: chart6; }} 
        
        .echarts-container {{
            width: 100%;
            height: 100%;
        }}
        
        .analysis-content {{
            padding: 15px;
            color: #bbdefb;
            font-size: 31px;
            line-height: 2.25;
            height: 100%;
            overflow-y: auto;
        }}
        
        .analysis-section {{
            margin-bottom: 15px;
        }}
        
        .analysis-section h4 {{
            color: #4fc3f7;
            margin-bottom: 8px;
            font-size: 20px;
            border-left: 3px solid #4fc3f7;
            padding-left: 8px;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 8px;
            margin-bottom: 10px;
        }}
        
        .stat-item {{
            background: rgba(79, 195, 247, 0.1);
            padding: 6px;
            border-radius: 4px;
            border-left: 2px solid #4fc3f7;
        }}
        
        .highlight {{
            color: #FFD700;
            font-weight: bold;
        }}
    </style>
</head>
<body>
    <div class="dashboard">
        <div class="header">
            <h1>星图数据：数链英才·职引未来</h1>
            <div class="time-display" id="currentTime"></div>
        </div>
        <div class="chart chart-6">
            <div class="chart-title">核心数据总览</div>
            <div class="chart-content">
                <div class="analysis-content">
                    <div class="analysis-section">
                        <div class="stats-grid">
                            <div class="stat-item">总职位数: <span class="highlight">{analysis['basic_stats']['total_positions']}</span> 个</div>
                            <div class="stat-item">覆盖城市: <span class="highlight">{analysis['basic_stats']['total_cities']}</span> 个</div>
                            <div class="stat-item">职位类型: <span class="highlight">{analysis['basic_stats']['total_positions_types']}</span> 种</div>
                            <div class="stat-item">公司数量: <span class="highlight">{analysis['basic_stats']['total_companies']}</span> 家</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        <div class="chart chart-2">
            <div class="chart-title">职位经验结构</div>
            <div class="chart-content">
                <div class="echarts-container">
                    {experience_html}
                </div>
            </div>
        </div>
        <div class="chart chart-3">
            <div class="chart-title">教育回报曲线</div>
            <div class="chart-content">
                <div class="echarts-container">
                    {salary_line_html}
                </div>
            </div>
        </div>
        <div class="map-container">
            <div class="map-title">职位地理分布</div>
            <div class="map-content">
                <div class="echarts-container">
                    {geo_html}
                </div>
            </div>
        </div>
        <div class="chart chart-4">
            <div class="chart-title">城市薪资对比</div>
            <div class="chart-content">
                <div class="echarts-container">
                    {salary_html}
                </div>
            </div>
        </div>
        <div class="chart chart-5">
            <div class="chart-title">福利关键词云</div>
            <div class="chart-content">
                <div class="echarts-container">
                    {wordcloud_html}
                </div>
            </div>
        </div>
        <div class="chart chart-1">
            <div class="chart-title">学历要求分析</div>
            <div class="chart-content">
                <div class="echarts-container">
                    {education_html}
                </div>
            </div>
        </div>
    </div>
    <script>
        function updateTime() {{
            const now = new Date();
            const year = now.getFullYear();
            const month = String(now.getMonth() + 1).padStart(2, '0');
            const day = String(now.getDate()).padStart(2, '0');
            const hours = String(now.getHours()).padStart(2, '0');
            const minutes = String(now.getMinutes()).padStart(2, '0');
            const seconds = String(now.getSeconds()).padStart(2, '0');
            
            const timeString = `${{year}}年${{month}}月${{day}}日 ${{hours}}:${{minutes}}:${{seconds}}`;
            document.getElementById('currentTime').textContent = timeString;
        }}
        updateTime();
        setInterval(updateTime, 1000);
    </script>
</body>
</html>
'''
    with open("大屏.html", "w", encoding="utf-8") as f:
        f.write(html_template)

if __name__ == "__main__":
    create_fixed_dashboard()