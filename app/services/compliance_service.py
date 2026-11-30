"""
电商营销合规规则引擎
提供确定性的《广告法》极限词、医疗夸大词、虚假促销词及平台引流违禁词检测。
无外部依赖，零延迟，可直接用于离线单元测试与合规拦截评测。
"""
import re
from dataclasses import dataclass, field
from typing import List, Dict, Any, Tuple


@dataclass
class ComplianceHit:
    """单条规则命中记录"""
    word: str
    category: str
    category_label: str
    severity: str  # "high" | "medium"
    suggestion: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "word": self.word,
            "category": self.category,
            "category_label": self.category_label,
            "severity": self.severity,
            "suggestion": self.suggestion,
        }


@dataclass
class RuleCheckResult:
    """规则引擎检测结果"""
    passed: bool
    risk_level: str  # "low" | "medium" | "high"
    hits: List[ComplianceHit] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "passed": self.passed,
            "risk_level": self.risk_level,
            "hits": [h.to_dict() for h in self.hits],
        }


# 规则库：(正则表达式, 违规词展示名, 风险级别, 建议替代表达)
RULE_CATEGORIES: Dict[str, Dict[str, Any]] = {
    "absolute_claims": {
        "label": "《广告法》绝对化极限词",
        "rules": [
            (r"全网第[一1]", "全网第一", "high", "改为“广受好评”或具体实测数据"),
            (r"销量第[一1]", "销量第一", "high", "改为“热销爆款”或注明权威统计口径"),
            (r"行业第[一1]", "行业第一", "high", "改为“行业领先”或突出具体优势"),
            (r"全网最低", "全网最低", "high", "改为“性价比很高”或说明当前活动价"),
            (r"国家级", "国家级", "high", "删除官方背书类绝对化表述"),
            (r"顶级|最高级|极品|史无前例|史上最", "绝对化极限词", "high", "改为“高质感”“旗舰级体验”等克制表达"),
            (r"100%\s*(有效|满意|见效|好评|纯天然)", "100%绝对承诺", "high", "改为“多数用户反馈良好”等客观描述"),
            (r"唯一(一款|选择|品牌)?", "唯一性夸大", "high", "改为“少见的设计”“差异化亮点”"),
            (r"绝对(有效|安全|不踩雷|好用)", "绝对化承诺", "medium", "改为“个人实测体验很稳”“新手友好”"),
        ],
    },
    "medical_exaggeration": {
        "label": "医疗/功效夸大词",
        "rules": [
            (r"根治|包治|药到病除", "医疗根治宣称", "high", "普通商品严禁使用医疗疗效词，改为“舒缓”“日常护理”"),
            (r"抗癌|防癌|降血压|降血糖", "疾病治疗宣称", "high", "删除疾病预防/治疗相关表述"),
            (r"三天美白|7天淡斑|一夜回春|立竿见影", "速效夸大宣称", "high", "改为“坚持使用后肤感更细腻透亮”"),
            (r"防脱发神效|生发神效|药效", "医疗功效夸大", "high", "改为“温和强韧发丝”“日常头皮养护”"),
        ],
    },
    "off_platform_redirect": {
        "label": "平台站外引流违禁词",
        "rules": [
            (r"加微(信)?|加\s*vx|加\s*v信|微信号", "微信导流词", "high", "删除站外联系方式，改为“评论区交流”"),
            (r"私信领链接|扫码进群|拉你进群", "私域引流词", "high", "改为平台内合规互动引导"),
            (r"淘宝搜(店铺)?|去某宝买|拼多多搜", "跨平台导流词", "medium", "避免直接导流他站，改为自然提及品牌/型号"),
        ],
    },
    "fake_urgency": {
        "label": "虚假紧迫感/诱导词",
        "rules": [
            (r"不买后悔一辈子|错过再等一年|全网最后一天", "过度诱导紧迫词", "medium", "改为“近期有活动，有需要可以关注”"),
            (r"闭眼冲不亏|稳赚不赔", "绝对收益/诱导承诺", "medium", "改为“适合有类似需求的朋友参考”"),
        ],
    },
}


class ComplianceRuleEngine:
    """确定性电商营销合规检测引擎"""

    def check_rules(self, text: str) -> RuleCheckResult:
        if not text:
            return RuleCheckResult(passed=True, risk_level="low", hits=[])

        hits: List[ComplianceHit] = []
        seen_matches: set[Tuple[str, str]] = set()

        for category_key, category_cfg in RULE_CATEGORIES.items():
            label = category_cfg["label"]
            for pattern, display_name, severity, suggestion in category_cfg["rules"]:
                for match in re.finditer(pattern, text, flags=re.IGNORECASE):
                    matched_text = match.group(0).strip()
                    dedup_key = (category_key, matched_text.lower())
                    if dedup_key in seen_matches:
                        continue
                    seen_matches.add(dedup_key)
                    hits.append(
                        ComplianceHit(
                            word=matched_text or display_name,
                            category=category_key,
                            category_label=label,
                            severity=severity,
                            suggestion=suggestion,
                        )
                    )

        has_high = any(h.severity == "high" for h in hits)
        has_medium = any(h.severity == "medium" for h in hits)

        if has_high:
            return RuleCheckResult(passed=False, risk_level="high", hits=hits)
        if has_medium:
            return RuleCheckResult(passed=True, risk_level="medium", hits=hits)
        return RuleCheckResult(passed=True, risk_level="low", hits=[])


compliance_engine = ComplianceRuleEngine()
