from docx2pdf import convert
import os

# 定义输入输出文件路径
input_file = 'D:/BA_Quant_Workshop/task2/包涵+TASK2.docx'
output_file = 'D:/BA_Quant_Workshop/task2/包涵+TASK2.pdf'

print(f"开始转换：{input_file}")
print(f"输出文件：{output_file}")

try:
    # 转换Word到PDF
    convert(input_file, output_file)
    print("转换成功！")
    
    # 检查PDF文件是否生成
    if os.path.exists(output_file):
        file_size = os.path.getsize(output_file)
        print(f"PDF文件已生成，大小：{file_size/1024:.2f} KB")
    else:
        print("警告：PDF文件未生成")
        
except Exception as e:
    print(f"转换失败：{e}")
    print("请确保已安装Microsoft Office Word")