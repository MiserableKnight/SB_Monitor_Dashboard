#!/usr/bin/env python3
"""探索数据格式"""
import pandas as pd
import sys

# 读取一个SB文件示例
print("=" * 80)
print("SB_One_Time文件示例 (2.xlsx):")
print("=" * 80)
df_sb = pd.read_excel("data/SB_One_Time/2.xlsx")
print(f"列名: {df_sb.columns.tolist()}")
print(f"\n数据形状: {df_sb.shape}")
print(f"\n前5行数据:")
print(df_sb.head(5).to_string())
print(f"\n数据类型:")
print(df_sb.dtypes)

# 读取主文件
print("\n" + "=" * 80)
print("主文件 (C909紧急重要类SB-20260225v2.xlsx):")
print("=" * 80)
df_main = pd.read_excel("data/C909紧急重要类SB-20260225v2.xlsx")
print(f"列名: {df_main.columns.tolist()}")
print(f"\n数据形状: {df_main.shape}")
print(f"\n前5行数据:")
print(df_main.head(5).to_string())
print(f"\n数据类型:")
print(df_main.dtypes)
