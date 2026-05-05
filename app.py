import os
import random
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

FALLBACK_JOKES = {
    "会议": [
        "今天的会议主题是'如何减少不必要的会议'，结果我们为此开了三个会。",
        "老板说'我就讲五分钟'的时候，会议室的时间流速会进入黑洞模式。",
        "我们公司的会议效率很高——五分钟能决定的事，只需要开两小时的会来确认。",
    ],
    "加班": [
        "我司弹性工作制的意思是：上班时间弹性压缩，下班时间弹性拉伸。",
        "同事说他在'内卷'，我看了看他的加班时长，这分明是'外卷'——把全组都卷进去了。",
        "HR说我们不提倡996，我们是'敏捷加班'——根据项目需求动态调整下班时间。",
    ],
    "摸鱼": [
        "真正的摸鱼大师，能在Excel全屏时让老板以为你在做数据透视表，其实你在规划五一度假路线。",
        "我的工位风水极佳——背靠墙、面朝走廊，Alt+Tab的响应速度比F1赛车还快。",
        "摸鱼也是一种高效工作——你在八小时内完成了两小时的工作，剩下的六小时是对效率的奖励。",
    ],
    "产品经理": [
        "产品经理说'这个需求很简单'，就像医生说'这个手术不疼'——说的和做的永远不是同一件事。",
        "程序员和产品经理最大的区别：一个写bug，一个创造bug的需求。",
        "产品经理的三大法宝：'加个简单的功能'、'这个很急'、'客户说不行'。",
    ],
    "程序员": [
        "程序员最怕的三句话：'这个很简单'、'需求改了'、'为什么线上没有这个问题？'",
        "代码review的时候，我才发现我写的不是代码，是一本犯罪小说——每个函数都有作案动机。",
        "一个程序员走进酒吧，点了-1杯酒，酒吧就炸了。",
    ],
    "团建": [
        "公司团建的本质是：花一天时间证明你和同事在一起比上班还累。",
        "团建最大的收获是发现市场部那个平时不说话的姑娘，抢凳子比你快。",
        "HR说团建是自愿的，但考勤表上写着：缺席者按旷工处理。",
    ],
    "OKR": [
        "我的OKR三件套：把去年的KPI翻译成英文、加20%的增量、在截止日前一周标记为已完成。",
        "写OKR就像写新年计划——写的时候雄心壮志，三个月后连文档链接都找不到了。",
        "O是'成为行业第一'，KR是'每天按时下班'，这两个之间唯一的共同点是都写在PPT里。",
    ],
    "报销": [
        "报销审批流程比我的代码还长：提交→主管→经理→总监→财务→财务主管→财务总监→财务的猫。",
        "出差报销三个月还没下来，我怀疑财务部在处理我的报销时用的是纸质审批——羊皮纸。",
        "财务说我的发票抬头写错了，我说那是你们公司注册的时候自己写的简称，财务沉默了。",
    ],
    "年终奖": [
        "老板说年终奖会'惊喜'，确实挺惊喜的——公司送的定制保温杯，上面还印着去年的logo。",
        "年终奖发了两张彩票，老板说'这是给你们一个实现财务自由的机会'。",
        "我的年终奖和我的代码注释一样——理论上应该存在，实际上不知道在哪里。",
    ],
    "社恐": [
        "电梯里遇到老板，我花了十秒钟决定是假装看手机还是真看手机。",
        "公司团建的破冰环节，我的冰比南极冰川还厚，把主持人也冻住了。",
        "最怕同事说'周末一起吃饭'——我的周末计划就是不见任何需要穿裤子的生物。",
    ],
    "调休": [
        "调休是我见过最成功的数学魔术：用五天的假换来一天的休。",
        "法定假日在周末不要怕，国家给你调休——用连续工作十二天来补偿。",
        "放假通知的潜台词翻译：'连休7天'=前后两个周末各补一天，你净赚了5天里的2天加班。",
    ],
}

SYSTEM_PROMPT = """你是一个幽默的职场段子手，擅长创作关于中国互联网/科技公司办公室日常的段子。
用户会给出一个主题，你需要生成3个关于该主题的有趣段子。

要求：
1. 每个段子1-2句话，短小精悍
2. 幽默、真实、有共鸣感
3. 适合中国互联网/科技公司的职场氛围
4. 不要重复，三个段子从不同角度吐槽
5. 用口语化的中文表达
6. 段子长度控制在30字以内

请直接返回3个段子，用换行分隔，不要编号，不要加任何前缀说明。"""


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/generate", methods=["POST"])
def generate():
    data = request.get_json()
    topic = data.get("topic", "").strip()

    if not topic:
        return jsonify({"error": "请输入主题"}), 400

    jokes, source = generate_with_claude(topic)
    return jsonify({"jokes": jokes, "source": source})


def generate_with_claude(topic):
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return fallback_jokes(topic), "fallback"

    try:
        from anthropic import Anthropic

        client = Anthropic(api_key=api_key)
        message = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=200,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": f"主题：{topic}"}],
        )
        text = message.content[0].text.strip()
        jokes = [j.strip() for j in text.split("\n") if j.strip()]
        if jokes:
            return jokes[:3], "ai"
        return fallback_jokes(topic), "fallback"
    except Exception:
        return fallback_jokes(topic), "fallback"


def fallback_jokes(topic):
    if topic in FALLBACK_JOKES:
        return FALLBACK_JOKES[topic]

    generic = [
        f"关于'{topic}'，老板说这是今年的战略重点——和去年的战略重点唯一的区别是PPT换了个颜色。",
        f"自从公司开始重视'{topic}'，我们的会议时长翻了一倍，但产出依然是零。",
        f"HR说要组织'{topic}'相关的培训，我看了看日历——周六全天，不包午饭。",
    ]
    return generic


if __name__ == "__main__":
    app.run(debug=True, port=5000)
