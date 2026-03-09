#!/usr/bin/env python3
"""SB Monitor Web Dashboard - Flask应用"""
from flask import Flask, render_template, jsonify, request
from pathlib import Path
import json
import sys

# 导入data_loader
from data_loader import SBDataLoader

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False

# 全局数据加载器
data_loader = None


def get_data_loader():
    """获取或创建数据加载器"""
    global data_loader
    if data_loader is None:
        # 获取项目根目录
        project_root = Path(__file__).parent.parent
        data_folder = project_root / "data"
        data_loader = SBDataLoader(data_folder=str(data_folder))
    return data_loader


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


@app.route('/api/stats/total')
def get_total_stats():
    """获取总体统计"""
    try:
        loader = get_data_loader()
        stats = loader.get_total_stats()
        return jsonify({
            "success": True,
            "data": stats
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/stats/summary')
def get_sb_summary():
    """获取SB汇总信息"""
    try:
        loader = get_data_loader()
        summary_df = loader.get_sb_summary()
        return jsonify({
            "success": True,
            "data": summary_df.to_dict(orient='records')
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/stats/soon-due')
def get_soon_due():
    """获取即将到期飞机列表"""
    try:
        loader = get_data_loader()

        # 获取参数
        threshold = request.args.get('threshold', 10.0, type=float)
        deadline_type = request.args.get('type', 'ALL')

        soon_due_df = loader.get_soon_due_aircraft(
            threshold_percent=threshold,
            deadline_type=deadline_type
        )

        return jsonify({
            "success": True,
            "data": soon_due_df.to_dict(orient='records'),
            "count": len(soon_due_df)
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/stats/company')
def get_company_summary():
    """获取公司汇总信息"""
    try:
        loader = get_data_loader()
        company_data = loader.get_company_summary()

        # 转换为JSON格式
        result = {}
        for company, df in company_data.items():
            result[company] = {
                "total": len(df),
                "completed": len(df[df["是否完成"] == "是"]),
                "pending": len(df[df["是否完成"] == "否"]),
                "data": df.to_dict(orient='records')
            }

        return jsonify({
            "success": True,
            "data": result
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/config')
def get_config():
    """获取配置"""
    return jsonify({
        "success": True,
        "data": {
            "threshold": 10.0,
            "deadlineTypes": ["ALL", "FH", "FC", "MO"]
        }
    })


if __name__ == '__main__':
    print("SB Monitor Dashboard 启动中...")
    print("请访问: http://localhost:5001")
    app.run(debug=True, host='0.0.0.0', port=5001)
