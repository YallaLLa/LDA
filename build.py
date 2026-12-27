"""Build the single-entry local Codex marketplace using only the standard library."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json,re
root=Path(__file__).resolve().parent
v='1.0.0'
label='LDA-'+v
def read(name):return (root/'src'/(name+'.md')).read_text('utf8').strip()
def build():
    prefix='lda/skills/lda/'
    yaml='''interface:
  display_name: "LDA · 计算科学学习教练"
  short_description: "结合实际表现，衔接数值原理、科学编程、实验和阶段复习"
  default_prompt: "请使用 $lda:lda 结合我已有的学习记录，从当前卡点接着讲。"
policy:
  allow_implicit_invocation: true'''
    menu={'computational-methods':'计算方法、建模、收敛与误差','scientific-programming':'科学计算编程、调试和代码审阅','numerical-experiments':'数值实验设计与结果判断'}
    body='''---
name: lda
description: 用于计算科学、数值分析与科学编程学习，按实际表现调整讲解，支持项目陪练、跨会话续学、进度与易错点复查。独立的纯数学或软件工程任务无需启用。
---

'''+read('coach')+'\n\n'+read('common')+'\n\n## 按需参考\n\n涉及专项时打开对应文件，围绕当前问题组织回答。资料缺失时说明限制。\n\n'+'\n'.join(f'- [{t}](references/{n}.md)' for n,t in menu.items())
    manifest={'$schema':'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json','name':'lda','version':v,'description':'Learning & Discovery Advisor · 计算科学学习教练'}
    market={'name':'lda-single','plugins':[{'name':'lda','source':{'source':'local','path':'./lda'},'policy':{'installation':'AVAILABLE','authentication':'ON_INSTALL'},'category':'Productivity'}]}
    files={'lda/plugin.json':json.dumps(manifest,ensure_ascii=False),'.agents/plugins/marketplace.json':json.dumps(market),prefix+'agents/openai.yaml':yaml,prefix+'SKILL.md':body}
    for n in [*menu,'continuity']:files[prefix+'references/'+n+'.md']=read(n)
    assert set(re.findall(r'\]\(([^)]+)\)',body))=={k[len(prefix):] for k in files if '/references/' in k}
    with ZipFile(root/(label+'.zip'),'w') as z:
        for name,s in sorted(files.items()):
            p=root/name
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes((s+'\n').encode())
            z.writestr(ZipInfo(name),p.read_bytes(),compress_type=ZIP_DEFLATED)
    print(label,len(files),'files')
if __name__=='__main__':build()
