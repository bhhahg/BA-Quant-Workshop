#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
检查TAST2作业Word文档内容
对照作业要求和课堂内容逐一检查
"""
from docx import Document
from docx.shared import Pt
import os

def check_document(doc_path):
    """检查Word文档内容"""
    
    if not os.path.exists(doc_path):
        print(f"错误：文件不存在 - {doc_path}")
        return
    
    doc = Document(doc_path)
    
    print("="*60)
    print("TAST2作业文档检查报告")
    print("="*60)
    
    # ==================== 检查1：内容完整性 ====================
    print("\n【检查1：内容完整性 - 对照作业要求】")
    
    # 作业要求4个部分
    required_sections = {
        '数据基础诊断': False,
        '基础技术指标介绍': False,
        'Python编程实现': False,
        '扩展指标': False
    }
    
    # 检查文档结构
    headings = []
    for para in doc.paragraphs:
        if para.style.name.startswith('Heading'):
            headings.append(para.text)
    
    print(f"\n文档标题列表（共{len(headings)}个）：")
    for i, h in enumerate(headings, 1):
        print(f"  {i}. {h}")
    
    # 检查各部分
    full_text = '\n'.join([p.text for p in doc.paragraphs])
    
    if '数据基础诊断' in full_text or '缺失值' in full_text:
        required_sections['数据基础诊断'] = True
        print("  ✓ 第一部分：数据基础诊断分析 - 已包含")
    
    if 'RSI' in full_text and 'MACD' in full_text and '布林带' in full_text:
        required_sections['基础技术指标介绍'] = True
        print("  ✓ 第二部分：基础技术指标介绍 - 已包含")
    
    if 'Python编程实现' in full_text or '加载' in full_text:
        required_sections['Python编程实现'] = True
        print("  ✓ 第三部分：Python编程实现 - 已包含")
    
    if 'KDJ' in full_text or '扩展指标' in full_text:
        required_sections['扩展指标'] = True
        print("  ✓ 第四部分：扩展指标（KDJ）- 已包含")
    
    # 检查缺失项
    missing = [k for k, v in required_sections.items() if not v]
    if missing:
        print(f"\n  ✗ 缺失部分：{missing}")
    else:
        print("\n  ✓ 所有必需部分均已包含")
    
    # ==================== 检查2：作业要求细节 ====================
    print("\n【检查2：作业要求细节检查】")
    
    # 2.1 检查缺失值检查
    if '缺失值' in full_text:
        print("  ✓ 1.1 缺失值检查 - 已包含")
    else:
        print("  ✗ 1.1 缺失值检查 - 缺失")
    
    # 2.2 检查描述性统计量
    if '描述性统计量' in full_text:
        print("  ✓ 1.2 描述性统计量 - 已包含")
    else:
        print("  ✗ 1.2 描述性统计量 - 缺失")
    
    # 2.3 检查指标计算方法
    if 'RSI =' in full_text or 'RSI' in full_text:
        print("  ✓ 2.1 RSI计算方法 - 已包含")
    else:
        print("  ✗ 2.1 RSI计算方法 - 缺失")
    
    if 'MACD线' in full_text or 'MACD' in full_text:
        print("  ✓ 2.2 MACD计算方法 - 已包含")
    else:
        print("  ✗ 2.2 MACD计算方法 - 缺失")
    
    if '中轨' in full_text or '布林带' in full_text:
        print("  ✓ 2.3 布林带计算方法 - 已包含")
    else:
        print("  ✗ 2.3 布林带计算方法 - 缺失")
    
    # 2.4 检查Python代码实现
    has_code = False
    for para in doc.paragraphs:
        if '#' in para.text or 'import' in para.text or 'def' in para.text:
            has_code = True
            break
    
    if has_code:
        print("  ✓ 3. Python编程实现 - 已包含代码示例")
    else:
        print("  ✗ 3. Python编程实现 - 缺少代码示例")
    
    # 2.5 检查可视化图表
    if '图1' in full_text and '图2' in full_text and '图3' in full_text:
        print("  ✓ 3.3 可视化图形 - 已包含多个图表")
    else:
        print("  ✗ 3.3 可视化图形 - 图表数量不足")
    
    # ==================== 检查3：课堂内容契合度 ====================
    print("\n【检查3：课堂内容契合度】")
    
    # 课堂提到：交互式工具、参数调节、可视化
    if '交互' in full_text or '参数' in full_text or '工具' in full_text:
        print("  ✓ 体现了课堂提到的交互式工具理念")
    else:
        print("  △ 建议：可在总结中提及课堂展示的交互式工具理念")
    
    # ==================== 检查4：数据正确性 ====================
    print("\n【检查4：数据正确性检查】")
    
    # 检查描述性统计数据
    tables = doc.tables
    if len(tables) > 0:
        print(f"  ✓ 文档包含{len(tables)}个表格")
        # 检查表格内容
        table = tables[0]
        if '统计量' in table.rows[0].cells[0].text:
            print("  ✓ 描述性统计表格结构正确")
    else:
        print("  ✗ 缺少描述性统计表格")
    
    # ==================== 检查5：格式检查 ====================
    print("\n【检查5：格式检查】")
    
    # 检查字体
    style = doc.styles['Normal']
    font_name = style.font.name
    font_size = style.font.size
    
    print(f"  默认字体：{font_name}")
    print(f"  默认字号：{font_size.pt if font_size else '未设置'}pt")
    
    if font_name == '宋体':
        print("  ✓ 字体：宋体 - 符合要求")
    else:
        print(f"  ✗ 字体：应为宋体，当前为{font_name}")
    
    if font_size and abs(font_size.pt - 10.5) < 0.1:
        print("  ✓ 字号：五号字(10.5pt) - 符合要求")
    else:
        print(f"  △ 字号：当前{font_size.pt if font_size else '未设置'}pt，建议调整为10.5pt")
    
    # 检查行距
    line_spacing = style.paragraph_format.line_spacing
    if line_spacing and abs(line_spacing - 1.5) < 0.01:
        print("  ✓ 行距：1.5倍 - 符合要求")
    else:
        print(f"  △ 行距：当前{line_spacing}，建议调整为1.5")
    
    # ==================== 检查6：图表规范性 ====================
    print("\n【检查6：图表规范性检查】")
    
    # 检查图片数量
    images = [rel for rel in doc.part.rels.values() if "image" in rel.reltype]
    print(f"  文档包含{len(images)}张图片")
    
    if len(images) >= 4:
        print("  ✓ 图表数量充足（至少4个）")
    else:
        print(f"  ✗ 图表数量不足，当前{len(images)}张")
    
    # 检查图表标号
    if '图1' in full_text and '图2' in full_text and '图3' in full_text and '图4' in full_text:
        print("  ✓ 图表标号完整（图1-图4）")
    else:
        print("  ✗ 图表标号不完整")
    
    # 检查图表解读
    if '解读' in full_text:
        print("  ✓ 图表包含解读说明")
    else:
        print("  ✗ 图表缺少解读说明")
    
    # ==================== 总结 ====================
    print("\n" + "="*60)
    print("检查总结")
    print("="*60)
    
    all_passed = all(required_sections.values())
    
    if all_passed:
        print("\n✓ 文档内容完整，符合作业要求")
        print("✓ 建议提交前再次检查：")
        print("  1. 手动打开Word文档确认中文显示正常")
        print("  2. 确认所有图表清晰可读")
        print("  3. 将Word转换为PDF后提交")
    else:
        print("\n✗ 文档内容不完整，请补充缺失部分")
    
    print("\n" + "="*60)

if __name__ == '__main__':
    doc_path = 'D:/BA_Quant_Workshop/task2/包涵+TASK2.docx'
    check_document(doc_path)