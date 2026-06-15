"""心情库 —— 内置所有心情定义。

每种心情包含：名称、mood_score_delta、stress_delta、energy_delta、
dog_state、dog_reply_templates。
"""

from dataclasses import dataclass, field
from typing import List
from pathlib import Path


@dataclass
class MoodDef:
    """单条心情定义。"""
    name: str
    mood_score_delta: int = 0
    stress_delta: int = 0
    energy_delta: int = 0
    dog_state: str = "happy"
    dog_reply_templates: List[str] = field(default_factory=list)

    def pick_reply(self) -> str:
        """随机选一条回复模板。"""
        import random
        if not self.dog_reply_templates:
            return "小狗看着你，歪了歪头。"
        return random.choice(self.dog_reply_templates)

    @property
    def icon_path(self) -> Path:
        """返回 assets/icons/moods/ 下对应的心情图标路径。"""
        _root = Path(__file__).resolve().parent.parent.parent
        icons_dir = _root / "assets" / "icons" / "moods"
        for p in sorted(icons_dir.glob("*.png")):
            # 文件名格式：01_开心.png
            if p.stem.endswith(f"_{self.name}"):
                return p
        return icons_dir / f"_{self.name}.png"  # 不存在也返回一个路径

    @property
    def icon_exists(self) -> bool:
        return self.icon_path.exists()


# ── 所有内置心情 ──────────────────────────────────────────────
ALL_MOODS: List[MoodDef] = [
    MoodDef(
        name="开心",
        mood_score_delta=+4,
        stress_delta=-1,
        energy_delta=+1,
        dog_state="happy",
        dog_reply_templates=[
            "小狗开心地转了个圈，好像也被你的开心传染了。",
            "你今天看起来亮亮的，小狗决定奖励你一枚小爪印。",
            "看到你开心，小狗尾巴摇得像小风扇一样。",
        ],
    ),
    MoodDef(
        name="难过",
        mood_score_delta=-3,
        stress_delta=+2,
        energy_delta=-2,
        dog_state="worried",
        dog_reply_templates=[
            "小狗轻轻蹭了蹭你：没关系，难过的时候可以靠一靠小狗。",
            "小狗安静地趴在你脚边，它不会离开的。",
            "小狗把脑袋搭在你膝盖上，什么也不说，只是陪着你。",
        ],
    ),
    MoodDef(
        name="惊喜",
        mood_score_delta=+5,
        stress_delta=-1,
        energy_delta=+2,
        dog_state="happy",
        dog_reply_templates=[
            "小狗跟着你一起惊讶了一下，然后开心地跳了起来！",
            "哇！小狗竖起了耳朵，替你高兴！",
        ],
    ),
    MoodDef(
        name="焦虑",
        mood_score_delta=-3,
        stress_delta=+4,
        energy_delta=-1,
        dog_state="worried",
        dog_reply_templates=[
            "小狗轻轻蹭了蹭你：先不用一下子解决全部，我们一点点来。",
            "小狗把爪子搭在你旁边，提醒你先深呼吸一下。",
            "小狗坐在你身边，想告诉你：现在的一切都会过去的。",
        ],
    ),
    MoodDef(
        name="疲惫",
        mood_score_delta=-2,
        stress_delta=+2,
        energy_delta=-3,
        dog_state="sleepy",
        dog_reply_templates=[
            "小狗叼来了小毯子，觉得你今天需要好好休息。",
            "今天已经很辛苦啦，小狗会安静陪你一会儿。",
            "小狗安静地靠过来，觉得你可以先休息一会儿。",
        ],
    ),
    MoodDef(
        name="平静",
        mood_score_delta=+2,
        stress_delta=-2,
        energy_delta=0,
        dog_state="calm",
        dog_reply_templates=[
            "小狗也安静地趴在你旁边，享受这一刻的平静。",
            "这样的时光真好，小狗微微眯起了眼睛。",
        ],
    ),
    MoodDef(
        name="兴奋",
        mood_score_delta=+5,
        stress_delta=-1,
        energy_delta=+2,
        dog_state="happy",
        dog_reply_templates=[
            "小狗跟着你一起蹦蹦跳跳！到底是什么好消息呀？",
            "你的兴奋让小狗也跑了好几圈，停不下来！",
        ],
    ),
    MoodDef(
        name="委屈",
        mood_score_delta=-2,
        stress_delta=+3,
        energy_delta=-1,
        dog_state="worried",
        dog_reply_templates=[
            "小狗心疼地看了你一眼，轻轻蹭了蹭你的手。",
            "小狗想告诉你：你值得被好好对待的。",
        ],
    ),
    MoodDef(
        name="愤怒",
        mood_score_delta=-3,
        stress_delta=+5,
        energy_delta=-1,
        dog_state="worried",
        dog_reply_templates=[
            "小狗小心翼翼地靠过来，不会说话但会陪着你。",
            "生气是可以的，小狗在旁边等你慢慢好起来。",
        ],
    ),
    MoodDef(
        name="无聊",
        mood_score_delta=-1,
        stress_delta=+1,
        energy_delta=-1,
        dog_state="calm",
        dog_reply_templates=[
            "小狗歪了歪头，要不要一起玩？",
            "无聊的话，小狗可以给你表演一个原地转圈。",
        ],
    ),
    MoodDef(
        name="孤独",
        mood_score_delta=-3,
        stress_delta=+3,
        energy_delta=-1,
        dog_state="worried",
        dog_reply_templates=[
            "你还有小狗呢，小狗一直在这里。",
            "小狗把脑袋蹭过来，想让你知道你不是一个人。",
        ],
    ),
    MoodDef(
        name="感动",
        mood_score_delta=+3,
        stress_delta=-2,
        energy_delta=+1,
        dog_state="happy",
        dog_reply_templates=[
            "小狗也湿了眼眶……才不是！是打哈欠而已。",
            "能被感动也是一件温柔的事呢，小狗蹭了蹭你。",
        ],
    ),
    MoodDef(
        name="期待",
        mood_score_delta=+3,
        stress_delta=-1,
        energy_delta=+1,
        dog_state="happy",
        dog_reply_templates=[
            "小狗跟着你一起期待，尾巴已经摇起来啦！",
            "期待的心情最棒了，小狗陪你一起等！",
        ],
    ),
    MoodDef(
        name="满足",
        mood_score_delta=+4,
        stress_delta=-2,
        energy_delta=+1,
        dog_state="calm",
        dog_reply_templates=[
            "小狗也心满意足地叹了口气，今天的你真好。",
            "满足的感觉像暖呼呼的被窝，小狗也钻了进来。",
        ],
    ),
    MoodDef(
        name="害羞",
        mood_score_delta=+1,
        stress_delta=0,
        energy_delta=0,
        dog_state="calm",
        dog_reply_templates=[
            "小狗歪了歪头，觉得你害羞的样子也很可爱。",
        ],
    ),
    MoodDef(
        name="紧张",
        mood_score_delta=-1,
        stress_delta=+3,
        energy_delta=-1,
        dog_state="worried",
        dog_reply_templates=[
            "小狗把毛茸茸的脑袋靠过来，深呼吸，你可以的。",
            "紧张也没关系，小狗会一直等到你准备好了。",
        ],
    ),
    MoodDef(
        name="放松",
        mood_score_delta=+3,
        stress_delta=-3,
        energy_delta=+2,
        dog_state="calm",
        dog_reply_templates=[
            "小狗也伸了个懒腰，和你一起享受放松的时光。",
            "舒服的时光，小狗的尾巴慢慢摇着。",
        ],
    ),
    MoodDef(
        name="迷茫",
        mood_score_delta=-2,
        stress_delta=+2,
        energy_delta=-1,
        dog_state="worried",
        dog_reply_templates=[
            "小狗虽然不懂太多，但它相信你最终会找到方向的。",
            "迷茫的时候就先休息一下，小狗帮你守着。",
        ],
    ),
    MoodDef(
        name="破防",
        mood_score_delta=-4,
        stress_delta=+5,
        energy_delta=-2,
        dog_state="worried",
        dog_reply_templates=[
            "小狗轻轻蹭了蹭你的手，没关系的，哭出来也没关系。",
            "小狗不会说话，但它一直在你身边。",
        ],
    ),
    MoodDef(
        name="摆烂",
        mood_score_delta=-1,
        stress_delta=-1,
        energy_delta=-2,
        dog_state="calm",
        dog_reply_templates=[
            "小狗也趴下了，今天就这样吧，一起摆烂也挺好。",
            "偶尔摆烂也是一种休息，小狗陪你。",
        ],
    ),
    MoodDef(
        name="充实",
        mood_score_delta=+4,
        stress_delta=-2,
        energy_delta=-1,
        dog_state="happy",
        dog_reply_templates=[
            "小狗看着充实的你，尾巴摇得很欢！",
            "今天过得很值，小狗替你高兴！",
        ],
    ),
    MoodDef(
        name="烦躁",
        mood_score_delta=-2,
        stress_delta=+4,
        energy_delta=-1,
        dog_state="worried",
        dog_reply_templates=[
            "小狗悄悄走到你旁边，不吵不闹，只是陪着你。",
            "烦躁的时候，先放一放也行的，小狗不会催你。",
        ],
    ),
    MoodDef(
        name="自豪",
        mood_score_delta=+5,
        stress_delta=-2,
        energy_delta=+2,
        dog_state="happy",
        dog_reply_templates=[
            "小狗替你骄傲！你真的很棒！",
            "小狗兴奋地转了三圈来庆祝你！",
        ],
    ),
    MoodDef(
        name="失落",
        mood_score_delta=-3,
        stress_delta=+2,
        energy_delta=-1,
        dog_state="worried",
        dog_reply_templates=[
            "小狗安静地坐到你旁边，失落的时候不用假装坚强。",
            "小狗用鼻子拱了拱你，想让你笑一笑。",
        ],
    ),
    MoodDef(
        name="治愈",
        mood_score_delta=+4,
        stress_delta=-3,
        energy_delta=+1,
        dog_state="happy",
        dog_reply_templates=[
            "小狗也觉得很治愈呢，蹭了蹭你的手。",
            "治愈的感觉真好，小狗的尾巴也跟着开心地摇了。",
        ],
    ),
    MoodDef(
        name="安心",
        mood_score_delta=+3,
        stress_delta=-3,
        energy_delta=+1,
        dog_state="calm",
        dog_reply_templates=[
            "安心的小狗闭上了眼睛，和你一起享受这份宁静。",
            "一切都会好的，小狗笃定地摇了摇尾巴。",
        ],
    ),
    MoodDef(
        name="害怕",
        mood_score_delta=-3,
        stress_delta=+4,
        energy_delta=-2,
        dog_state="worried",
        dog_reply_templates=[
            "小狗挡在你前面，汪了一声，想保护你。",
            "不要怕，小狗在这里陪你。",
        ],
    ),
    MoodDef(
        name="尴尬",
        mood_score_delta=-1,
        stress_delta=+1,
        energy_delta=0,
        dog_state="calm",
        dog_reply_templates=[
            "小狗假装没看到，但其实偷偷看了你一眼。",
            "尴尬的事情很快就会被忘记的，小狗保证。",
        ],
    ),
    MoodDef(
        name="感激",
        mood_score_delta=+3,
        stress_delta=-2,
        energy_delta=+1,
        dog_state="happy",
        dog_reply_templates=[
            "小狗感受到你的温柔，尾巴轻轻摇了摇。",
            "会感恩的你，小狗也很感激能陪在你身边。",
        ],
    ),
    MoodDef(
        name="后悔",
        mood_score_delta=-3,
        stress_delta=+3,
        energy_delta=-1,
        dog_state="worried",
        dog_reply_templates=[
            "小狗蹭了蹭你：已经发生的事就让它过去吧，明天会更好的。",
            "小狗觉得你已经很好了，不要再责怪自己了。",
        ],
    ),
    MoodDef(
        name="释然",
        mood_score_delta=+3,
        stress_delta=-3,
        energy_delta=+1,
        dog_state="calm",
        dog_reply_templates=[
            "小狗看到你释然了，也松了一口气。",
            "放下的感觉真好，小狗陪你慢慢走。",
        ],
    ),
    MoodDef(
        name="沮丧",
        mood_score_delta=-4,
        stress_delta=+3,
        energy_delta=-2,
        dog_state="worried",
        dog_reply_templates=[
            "小狗把下巴搁在你的手上，它想告诉你一切会好起来的。",
            "沮丧的时候什么都不要做也没关系，小狗陪着你。",
        ],
    ),
    MoodDef(
        name="温暖",
        mood_score_delta=+4,
        stress_delta=-2,
        energy_delta=+1,
        dog_state="happy",
        dog_reply_templates=[
            "小狗靠过来，毛茸茸的，像一个小暖炉。",
            "温暖的你让小狗也想靠过来蹭一蹭。",
        ],
    ),
    MoodDef(
        name="有压力",
        mood_score_delta=-2,
        stress_delta=+5,
        energy_delta=-1,
        dog_state="worried",
        dog_reply_templates=[
            "小狗看到你皱了眉头，轻轻用爪子拍了拍你。",
            "压力大的时候就摸摸小狗吧，它会一直在这里。",
        ],
    ),
    MoodDef(
        name="没动力",
        mood_score_delta=-2,
        stress_delta=+1,
        energy_delta=-3,
        dog_state="calm",
        dog_reply_templates=[
            "没动力的时候，就先做一件很小的事吧，小狗相信你。",
            "小狗叼来了小零食，吃完再说也行的。",
        ],
    ),
    MoodDef(
        name="想休息",
        mood_score_delta=0,
        stress_delta=-1,
        energy_delta=-2,
        dog_state="sleepy",
        dog_reply_templates=[
            "小狗打了个哈欠，它也觉得是时候休息了。",
            "去休息吧，小狗帮你看着世界，等你回来。",
        ],
    ),
    MoodDef(
        name="想努力",
        mood_score_delta=+3,
        stress_delta=+1,
        energy_delta=+2,
        dog_state="happy",
        dog_reply_templates=[
            "小狗给你加油！汪汪！你一定可以的！",
            "想努力的你闪闪发光，小狗给你叼来了小爪印。",
        ],
    ),
    MoodDef(
        name="被鼓励",
        mood_score_delta=+4,
        stress_delta=-2,
        energy_delta=+2,
        dog_state="happy",
        dog_reply_templates=[
            "被鼓励的感觉真好，小狗也跟着开心！",
            "小狗也要鼓励你：你已经很棒了！",
        ],
    ),
    MoodDef(
        name="被打击",
        mood_score_delta=-4,
        stress_delta=+5,
        energy_delta=-2,
        dog_state="worried",
        dog_reply_templates=[
            "小狗心疼地蹭了蹭你，别让别人定义你。",
            "被打击也没关系，在小狗心里你一直是最棒的。",
        ],
    ),
]

# 以名称为键的字典，方便查找
MOOD_MAP: dict[str, MoodDef] = {m.name: m for m in ALL_MOODS}

# 主心情名称列表
MOOD_NAMES: List[str] = [m.name for m in ALL_MOODS]


def get_mood(name: str) -> MoodDef:
    """根据心情名称返回 MoodDef，找不到则返回中性默认值。"""
    return MOOD_MAP.get(name, MoodDef(
        name=name,
        mood_score_delta=0,
        stress_delta=0,
        energy_delta=0,
        dog_state="calm",
        dog_reply_templates=["小狗看着你，歪了歪头。"],
    ))
