#!/usr/bin/env python3
"""数据加载器 - 加载和处理SB监控数据"""
import pandas as pd
from pathlib import Path
from typing import Dict, List, Tuple
import re


class SBDataLoader:
    """SB数据加载器"""

    def __init__(self, data_folder: str = "data"):
        """
        初始化数据加载器

        Args:
            data_folder: 数据文件夹路径
        """
        self.data_folder = Path(data_folder)
        self.sb_main_file = self.data_folder / "C909紧急重要类SB-20260225v2.xlsx"
        self.sb_onetime_folder = self.data_folder / "SB_One_Time"

        self.main_df = None
        self.sb_details = {}  # {sb_id: DataFrame}

        self._load_data()

    def _load_data(self):
        """加载所有数据"""
        print(f"加载主文件: {self.sb_main_file}")
        self.main_df = pd.read_excel(self.sb_main_file)
        print(f"主文件加载完成，共 {len(self.main_df)} 条SB记录")

        # 加载所有SB详情文件
        excel_files = list(self.sb_onetime_folder.glob("*.xlsx"))
        excel_files = [f for f in excel_files if not f.name.startswith("~$")]

        print(f"加载SB详情文件，共 {len(excel_files)} 个文件")
        for excel_file in excel_files:
            try:
                sb_id = int(excel_file.stem)
                df = pd.read_excel(excel_file)
                self.sb_details[sb_id] = df
            except Exception as e:
                print(f"警告: 加载文件 {excel_file.name} 时出错: {e}")

        print(f"SB详情加载完成，共 {len(self.sb_details)} 个文件")

    def parse_calculation_node(self, node_str: str) -> Dict[str, float]:
        """
        解析计算节点字符串

        Args:
            node_str: 计算节点字符串，如 "15000//" 或 "4000/4000/24"

        Returns:
            包含FH、FC、MO的字典
        """
        parts = node_str.split("/")
        result = {"FH": None, "FC": None, "MO": None}

        if len(parts) >= 1 and parts[0]:
            result["FH"] = float(parts[0])
        if len(parts) >= 2 and parts[1]:
            result["FC"] = float(parts[1])
        if len(parts) >= 3 and parts[2]:
            result["MO"] = float(parts[2])

        return result

    def parse_deadline(self, deadline_str: str) -> Dict[str, any]:
        """
        解析SB中完成期限字符串

        Args:
            deadline_str: 完成期限字符串，如 "9000FH（以2016年4月7日为起点）"

        Returns:
            包含类型(FH/FC/MO)、值、起点的字典
        """
        result = {"type": None, "value": None, "start": None}

        # 检查是否为空或NaN
        if pd.isna(deadline_str) or deadline_str == "":
            return result

        # 匹配模式：数字+FH/FC/MO
        pattern = r"(\d+(?:\.\d+)?)\s*(FH|FC|MO)"
        match = re.search(pattern, str(deadline_str), re.IGNORECASE)

        if match:
            result["type"] = match.group(2).upper()
            result["value"] = float(match.group(1))

        return result

    def get_sb_summary(self) -> pd.DataFrame:
        """
        获取SB汇总信息

        Returns:
            包含每个SB完成度的DataFrame
        """
        summary_data = []

        for _, row in self.main_df.iterrows():
            sb_id = row["序号"]
            sb_code = row["SB编号"]
            sb_name = row["SB名称"]
            sb_category = row["类别"]
            deadline_str = row["SB中完成期限"]

            # 解析完成期限
            deadline_info = self.parse_deadline(deadline_str)

            # 获取该SB的详情
            if sb_id not in self.sb_details:
                continue

            sb_detail_df = self.sb_details[sb_id]

            total_aircraft = len(sb_detail_df)

            # 统计完成情况
            completed_count = 0
            pending_count = 0
            soon_due_count = 0
            overdue_count = 0

            for _, aircraft in sb_detail_df.iterrows():
                calc_node_str = aircraft["计算节点"]
                calc_node = self.parse_calculation_node(calc_node_str)

                # 判断是否完成（如果有计算节点）
                is_completed = False
                is_soon_due = False
                is_overdue = False

                deadline_type = deadline_info["type"]
                deadline_value = deadline_info["value"]

                if deadline_type and deadline_value:
                    current_value = None
                    if deadline_type == "FH" and "FH" in calc_node:
                        current_value = aircraft["FH"]
                    elif deadline_type == "FC" and "FC" in calc_node:
                        current_value = aircraft["FC"]
                    elif deadline_type == "MO" and "MO" in calc_node:
                        current_value = aircraft["MO"]

                    if pd.notna(current_value):
                        # 计算剩余值
                        remaining = deadline_value - current_value

                        if remaining <= 0:
                            is_completed = True
                            completed_count += 1
                        elif remaining <= 100:  # 默认100为阈值
                            if remaining <= 0:
                                is_completed = True
                            elif remaining <= 50:
                                is_overdue = True
                                overdue_count += 1
                            else:
                                is_soon_due = True
                                soon_due_count += 1
                        else:
                            pending_count += 1
                    else:
                        pending_count += 1
                else:
                    pending_count += 1

            completion_rate = (completed_count / total_aircraft * 100) if total_aircraft > 0 else 0

            summary_data.append({
                "SB序号": sb_id,
                "SB编号": sb_code,
                "SB名称": sb_name,
                "类别": sb_category,
                "完成期限": deadline_str,
                "监控机型数": total_aircraft,
                "已完成": completed_count,
                "即将到期": soon_due_count,
                "已过期": overdue_count,
                "未开始": pending_count,
                "完成率": round(completion_rate, 2)
            })

        return pd.DataFrame(summary_data)

    def get_soon_due_aircraft(self, threshold_percent: float = 10.0, deadline_type: str = "ALL") -> pd.DataFrame:
        """
        获取即将到期的飞机列表

        Args:
            threshold_percent: 到期阈值百分比（默认10%，即剩余10%以内）
            deadline_type: 筛选类型（FH/FC/MO/ALL）

        Returns:
            即将到期的飞机列表
        """
        soon_due_list = []

        for _, row in self.main_df.iterrows():
            sb_id = row["序号"]
            sb_code = row["SB编号"]
            sb_name = row["SB名称"]
            deadline_str = row["SB中完成期限"]

            # 解析完成期限
            deadline_info = self.parse_deadline(deadline_str)

            if sb_id not in self.sb_details:
                continue

            sb_detail_df = self.sb_details[sb_id]

            for _, aircraft in sb_detail_df.iterrows():
                calc_node_str = aircraft["计算节点"]
                calc_node = self.parse_calculation_node(calc_node_str)

                deadline_type_req = deadline_info["type"]
                deadline_value = deadline_info["value"]

                if not deadline_type_req or not deadline_value:
                    continue

                # 类型筛选
                if deadline_type != "ALL" and deadline_type_req != deadline_type:
                    continue

                current_value = None
                if deadline_type_req == "FH" and "FH" in calc_node and pd.notna(aircraft["FH"]):
                    current_value = aircraft["FH"]
                elif deadline_type_req == "FC" and "FC" in calc_node and pd.notna(aircraft["FC"]):
                    current_value = aircraft["FC"]
                elif deadline_type_req == "MO" and "MO" in calc_node and pd.notna(aircraft["MO"]):
                    current_value = aircraft["MO"]

                if pd.notna(current_value):
                    remaining = deadline_value - current_value
                    remaining_percent = (remaining / deadline_value * 100) if deadline_value > 0 else 0

                    if 0 < remaining_percent <= threshold_percent:
                        soon_due_list.append({
                            "SB序号": sb_id,
                            "SB编号": sb_code,
                            "SB名称": sb_name,
                            "运营人": aircraft["运营人"],
                            "机号": aircraft["机号"],
                            "机型": aircraft["机型"],
                            "类型": deadline_type_req,
                            "当前值": round(current_value, 2),
                            "限值": deadline_value,
                            "剩余": round(remaining, 2),
                            "剩余百分比": round(remaining_percent, 2)
                        })

        return pd.DataFrame(soon_due_list)

    def get_company_summary(self) -> Dict[str, pd.DataFrame]:
        """
        按公司统计SB完成情况

        Returns:
            {公司名: DataFrame} 的字典
        """
        company_data = {}

        # 获取所有公司名称
        companies = set()
        for col in self.main_df.columns:
            if col not in ["序号", "SB编号", "SB名称", "版次", "类别", "ATA章节", "SB有效性", "SB发布时间",
                          "包含已交付飞机的架次数量", "SB中完成期限", "CIS平台反馈贯彻情况（已贯彻架次）",
                          "需提醒贯彻及录入架次", "需提醒贯彻及录入架次数量", "备注", "关联事件编号",
                          "关联事件名称", "风险等级", "涉及CAD", "衍生型"]:
                companies.add(col)

        for company in companies:
            company_sb_list = []

            for _, row in self.main_df.iterrows():
                sb_id = row["序号"]
                sb_code = row["SB编号"]
                sb_name = row["SB名称"]

                # 检查该公司是否需要执行此SB
                company_status = row.get(company, "")
                if pd.isna(company_status) or company_status == "":
                    continue

                # 解析该公司的飞机列表
                aircraft_numbers = str(company_status).split("、")
                aircraft_numbers = [a.strip() for a in aircraft_numbers if a.strip()]

                if not aircraft_numbers:
                    continue

                # 获取SB详情
                if sb_id not in self.sb_details:
                    continue

                sb_detail_df = self.sb_details[sb_id]

                # 检查每架飞机的完成情况
                for aircraft_num in aircraft_numbers:
                    # 查找飞机
                    aircraft_rows = sb_detail_df[
                        sb_detail_df["飞机序列号"].astype(str) == aircraft_num
                    ]

                    if aircraft_rows.empty:
                        continue

                    aircraft_row = aircraft_rows.iloc[0]

                    # 判断是否完成
                    calc_node_str = aircraft_row["计算节点"]
                    calc_node = self.parse_calculation_node(calc_node_str)

                    deadline_str = row["SB中完成期限"]
                    deadline_info = self.parse_deadline(deadline_str)

                    deadline_type = deadline_info["type"]
                    deadline_value = deadline_info["value"]

                    is_completed = False
                    current_value = None
                    remaining = None

                    if deadline_type and deadline_value:
                        if deadline_type == "FH" and "FH" in calc_node:
                            current_value = aircraft_row["FH"]
                        elif deadline_type == "FC" and "FC" in calc_node:
                            current_value = aircraft_row["FC"]
                        elif deadline_type == "MO" and "MO" in calc_node:
                            current_value = aircraft_row["MO"]

                        if pd.notna(current_value):
                            remaining = deadline_value - current_value
                            is_completed = remaining <= 0

                    company_sb_list.append({
                        "SB序号": sb_id,
                        "SB编号": sb_code,
                        "SB名称": sb_name,
                        "飞机序列号": aircraft_num,
                        "机号": aircraft_row["机号"],
                        "机型": aircraft_row["机型"],
                        "类型": deadline_type,
                        "当前值": round(current_value, 2) if pd.notna(current_value) else None,
                        "限值": deadline_value,
                        "剩余": round(remaining, 2) if pd.notna(remaining) else None,
                        "是否完成": "是" if is_completed else "否"
                    })

            if company_sb_list:
                company_data[company] = pd.DataFrame(company_sb_list)

        return company_data

    def get_total_stats(self) -> Dict:
        """
        获取总体统计信息

        Returns:
            包含总体统计的字典
        """
        summary_df = self.get_sb_summary()

        total_sb = int(len(summary_df))
        total_aircraft = int(summary_df["监控机型数"].sum())

        total_completed = int(summary_df["已完成"].sum())
        total_soon_due = int(summary_df["即将到期"].sum())
        total_overdue = int(summary_df["已过期"].sum())
        total_pending = int(summary_df["未开始"].sum())

        avg_completion_rate = float(summary_df["完成率"].mean())

        return {
            "总SB数": total_sb,
            "监控机型总数": total_aircraft,
            "已完成总数": total_completed,
            "即将到期总数": total_soon_due,
            "已过期总数": total_overdue,
            "未开始总数": total_pending,
            "平均完成率": round(avg_completion_rate, 2)
        }


if __name__ == "__main__":
    # 测试代码
    loader = SBDataLoader()

    print("\n" + "=" * 80)
    print("总体统计:")
    print("=" * 80)
    stats = loader.get_total_stats()
    for key, value in stats.items():
        print(f"{key}: {value}")

    print("\n" + "=" * 80)
    print("SB汇总（前10条）:")
    print("=" * 80)
    summary_df = loader.get_sb_summary()
    print(summary_df.head(10).to_string())

    print("\n" + "=" * 80)
    print("即将到期飞机（前10条）:")
    print("=" * 80)
    soon_due_df = loader.get_soon_due_aircraft(threshold_percent=10.0)
    print(soon_due_df.head(10).to_string())
