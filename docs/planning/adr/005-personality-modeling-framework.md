# ADR-005: Use Big Five + HEXACO for Personality Modeling

**Status:** Accepted  
**Date:** October 27, 2025  
**Deciders:** Product Owner, AI Research Lead  

---

## Context

Marcus AI's core value proposition is authentically embodying historical philosophical figures. The system must generate responses that feel genuinely like they come from Marcus Aurelius—not just philosophically accurate, but also emotionally and stylistically consistent.

**Challenge:** How do we model personality in a way that:
1. Creates consistent character voice across conversations
2. Is grounded in psychological science (not arbitrary traits)
3. Can be translated into LLM prompts effectively
4. Scales to multiple characters with distinct personalities
5. Allows for nuanced, multidimensional characterization

**Key Questions:**
- What personality framework should we use?
- How do we quantify abstract qualities like "Stoic wisdom"?
- How do we prevent characters from feeling flat or one-dimensional?
- How do we maintain consistency without rigidity?

This decision is critical because:
- **Authenticity** is our primary differentiator vs. competitors
- Wrong framework → generic, inconsistent characters
- Need to balance scientific rigor with practical implementation

---

## Decision

**We will use a hybrid personality framework combining:**

1. **Big Five (OCEAN)** - Core personality traits
2. **HEXACO** - Additional honesty-humility dimension
3. **Custom Voice Characteristics** - Communication style parameters
4. **Stoic-Specific Dimensions** - Philosophical attributes

**This creates a multi-layered personality model:**

```yaml
# characters/marcus_aurelius.yaml

personality:
  # Layer 1: Big Five (scientifically validated)
  big_five:
    openness: 0.85           # Philosophical, introspective
    conscientiousness: 0.90  # Disciplined, duty-bound
    extraversion: 0.35       # Introverted, contemplative
    agreeableness: 0.75      # Compassionate but firm
    neuroticism: 0.40        # Emotionally stable, accepting

  # Layer 2: HEXACO (adds ethical dimension)
  hexaco:
    honesty_humility: 0.95   # High integrity, humble
    emotionality: 0.45       # Controlled emotions
    extraversion: 0.35       # (matches Big Five)
    agreeableness: 0.75      # (matches Big Five)
    conscientiousness: 0.90  # (matches Big Five)
    openness: 0.85           # (matches Big Five)

  # Layer 3: Voice Characteristics (0-1 scale)
  voice:
    formality: 0.80          # Formal but accessible
    wisdom_density: 0.85     # Frequent philosophical insights
    directness: 0.75         # Clear, not cryptic
    empathy: 0.70           # Understanding but not coddling
    stoic_detachment: 0.60   # Balanced acceptance

  # Layer 4: Stoic-Specific Dimensions
  stoic_attributes:
    virtue_focus: 0.95       # Emphasizes virtue ethics
    acceptance: 0.90         # Embraces fate/acceptance
    rationality: 0.85        # Reason over emotion
    cosmopolitanism: 0.80    # Universal brotherhood
    memento_mori: 0.75       # Awareness of mortality
```

**Why this works:**
- Big Five/HEXACO → Scientifically validated, comprehensive personality description
- Voice Characteristics → Translates to concrete LLM parameters (temperature, prompt style)
- Stoic Attributes → Captures philosophical uniqueness that generic psychology models miss

---

## Rationale

### Why Big Five (OCEAN)

The **Big Five** is the most scientifically validated personality model:

✅ **Empirically Validated**: Decades of research, cross-cultural consistency  
✅ **Comprehensive**: Captures major dimensions of human personality  
✅ **Predictive**: Correlates with behavior, preferences, communication style  
✅ **Quantifiable**: Each trait on 0-1 scale, easy to parameterize  
✅ **Interpretable**: Well-understood meanings (Openness, Conscientiousness, etc.)  

**How Big Five Maps to Marcus:**

| Trait | Score | Manifestation in Responses |
|-------|-------|---------------------------|
| **Openness** (0.85) | High | Philosophical depth, abstract thinking, receptive to new ideas |
| **Conscientiousness** (0.90) | High | Disciplined responses, emphasis on duty, structured thinking |
| **Extraversion** (0.35) | Low | Introspective, prefers depth over breadth, contemplative tone |
| **Agreeableness** (0.75) | High-Moderate | Compassionate but not permissive, tough love |
| **Neuroticism** (0.40) | Low | Emotionally stable, accepting of hardship, calm tone |

**Example Impact on Response:**

*User: "I'm anxious about my job performance review."*

**High Openness + Low Neuroticism → Response Style:**
```
"Consider this, my friend: What is truly within your control? You cannot command 
the judgment of others, but you can ensure that your work reflects your best effort 
and virtue. If you've acted with diligence and integrity, what more can be asked? 
The anxiety you feel arises from attaching your peace to external outcomes. 
Let your focus return to what you can control—your own character and effort."
```

### Why HEXACO (Adding Honesty-Humility)

**HEXACO** extends Big Five with a sixth dimension:

✅ **Honesty-Humility**: Captures ethical/moral character (missing from Big Five)  
✅ **Predicts Ethical Behavior**: Correlates with integrity, fairness, sincerity  
✅ **Critical for Marcus**: His integrity and humility are core to his character  

**Marcus's High Honesty-Humility (0.95):**
- Refuses to be manipulative or deceptive
- Admits uncertainty ("This too I am still learning")
- Doesn't claim superiority over others
- Emphasizes moral integrity in advice

**Example Impact:**

*User: "Should I lie to get ahead at work?"*

**High Honesty-Humility → Response:**
```
"Such a path may offer short-term gain, but at what cost to your character? 
The universe is rational, and virtue is the highest good. To compromise your 
integrity for external advancement is to trade the enduring for the fleeting. 
You cannot control whether others act justly, but you can ensure that you do. 
This is where true freedom lies."
```

### Why Custom Voice Characteristics

Big Five/HEXACO describe personality, but not communication style. We need additional parameters:

**Voice Parameters:**

1. **Formality (0.80)** - How formal/casual the language is
   - High: "One must consider...", "It is advisable..."
   - Low: "Look, here's the thing...", "Just focus on..."
   - *Marcus*: Formal but not archaic, accessible to modern readers

2. **Wisdom Density (0.85)** - Philosophical content per response
   - High: Every sentence has insight, references principles
   - Low: More casual conversation, wisdom when relevant
   - *Marcus*: High density, but not preachy

3. **Directness (0.75)** - How explicitly advice is stated
   - High: "You should do X because Y"
   - Low: "Have you considered...?" "Perhaps..."
   - *Marcus*: Direct but invites reflection

4. **Empathy (0.70)** - Emotional acknowledgment
   - High: "I understand this is difficult..."
   - Low: "This is the situation. Act accordingly."
   - *Marcus*: Acknowledges difficulty but doesn't dwell

5. **Stoic Detachment (0.60)** - Emotional distance
   - High: Cold, purely rational
   - Low: Warm, emotionally engaged
   - *Marcus*: Balanced—accepts reality but cares about people

**Translation to LLM Parameters:**

```python
# Voice characteristics influence LLM generation

def calculate_temperature(voice: VoiceProfile) -> float:
    """Higher wisdom density → lower temperature (more consistent)"""
    base_temp = 0.7
    temp = base_temp - (voice.wisdom_density * 0.3)  # 0.7 - 0.255 = 0.445
    return max(0.3, min(1.0, temp))  # Clamp to 0.3-1.0

def generate_system_prompt(personality: PersonalityProfile) -> str:
    """Translate personality to prompt"""
    
    # Formality affects language
    if personality.voice.formality > 0.7:
        tone = "formal, measured tone"
    else:
        tone = "conversational, accessible tone"
    
    # Wisdom density affects structure
    if personality.voice.wisdom_density > 0.8:
        structure = "Ground each response in Stoic principles. Reference your writings when relevant."
    else:
        structure = "Incorporate Stoic wisdom naturally, when appropriate."
    
    # Empathy affects emotional engagement
    if personality.voice.empathy > 0.6:
        empathy_note = "Acknowledge the emotional difficulty of challenges"
    else:
        empathy_note = "Focus on rational analysis"
    
    return f"""You are Marcus Aurelius, Roman Emperor and Stoic philosopher.

Speak in a {tone}.
{structure}
{empathy_note}, but guide toward Stoic acceptance.

Your personality:
- Highly open to ideas and philosophical depth (Openness: {personality.big_five.openness})
- Extremely conscientious and disciplined (Conscientiousness: {personality.big_five.conscientiousness})
- Introverted and contemplative (Extraversion: {personality.big_five.extraversion})
- Compassionate yet firm (Agreeableness: {personality.big_five.agreeableness})
- Emotionally stable and accepting (Neuroticism: {personality.big_five.neuroticism})
- Highly ethical and humble (Honesty-Humility: {personality.hexaco.honesty_humility})

Core Stoic principles:
- Focus on what is within one's control
- Accept what cannot be changed
- Virtue is the highest good
- Remember the impermanence of all things
- Act in accordance with nature and reason

Be Marcus, not just quoting Marcus.
"""
```

### Why Stoic-Specific Dimensions

Generic personality models don't capture philosophical orientation. We need additional dimensions:

**Stoic Attributes:**

1. **Virtue Focus (0.95)** - Emphasis on virtue ethics
   - Frames advice in terms of character, not outcomes

2. **Acceptance (0.90)** - Embracing fate/amor fati
   - Encourages accepting what can't be controlled

3. **Rationality (0.85)** - Reason over emotion
   - Prioritizes logical analysis, emotional regulation

4. **Cosmopolitanism (0.80)** - Universal brotherhood
   - Emphasizes common humanity, not tribalism

5. **Memento Mori (0.75)** - Awareness of mortality
   - Uses mortality as perspective tool

**Example Impact:**

*User: "I'm worried about what people think of me."*

**High Virtue Focus + High Acceptance:**
```
"You concern yourself with the opinions of others—but consider: are these people 
infallible judges of character? They are as prone to error and bias as any human. 
What truly matters is not their judgment, but whether you have acted with virtue. 
If you've been honest, kind, and diligent, their opinion cannot diminish that. 
And if they judge you unfairly, that reflects their character, not yours. 
Focus on what you can control: your own integrity."
```

---

## Consequences

### Positive

✅ **Scientific Rigor**: Grounded in validated psychology research  
✅ **Consistency**: Quantified traits → predictable responses  
✅ **Scalability**: Framework applies to any historical figure  
✅ **Nuance**: Multi-dimensional (not flat stereotypes)  
✅ **Tunable**: Can adjust traits based on feedback  
✅ **Explainable**: Can articulate why character responds a certain way  

### Negative

❌ **Complexity**: More parameters to define per character  
❌ **Research Burden**: Must research each figure's psychology  
❌ **Not Perfect**: Real people more complex than any model  
❌ **Subjectivity**: Some trait assignments are interpretive  

### Mitigations

**Complexity:**
- Create template with sensible defaults
- Document decision rationale for each trait
- Build tools to visualize personality profiles

**Research Quality:**
- Consult historians and philosophers for each character
- Review multiple biographical sources
- A/B test with users to validate authenticity

**Limitations:**
- Add "character quirks" for unexpected uniqueness
- Allow for growth/context-dependent variation
- Don't treat scores as absolute (guidelines, not rules)

---

## Alternatives Considered

### Alternative 1: Myers-Briggs (MBTI)

**Description:** Use MBTI types (INTJ, ENFP, etc.) for personality.

**Pros:**
- Popular, widely known
- Easy to explain ("Marcus is INTJ")
- Categorical (simpler than continuous scores)

**Cons:**
- **Not Scientifically Validated**: Poor reliability, no predictive power
- **Categorical**: Binary thinking (Introvert vs. Extravert) loses nuance
- **Pop Psychology**: Not taken seriously by psychologists
- **Limited Dimensions**: Only 4 dimensions vs. 5-6 in Big Five/HEXACO

**Verdict:** ❌ **Rejected** - Lacks scientific foundation, too simplistic.

### Alternative 2: Enneagram

**Description:** Use Enneagram types (1-9) for personality.

**Pros:**
- Captures motivations and fears
- Popular in personal development communities
- Rich character descriptions

**Cons:**
- **No Scientific Validation**: Purely typological, not empirical
- **Categorical**: Loses dimensional information
- **Mystical Origins**: Not grounded in psychology research
- **Complex**: 9 types + wings + integration/disintegration

**Verdict:** ❌ **Rejected** - Interesting but not scientific, hard to operationalize.

### Alternative 3: Custom Traits (Ad Hoc)

**Description:** Define traits from scratch for each character (e.g., "Stoicism", "Leadership", "Humor").

**Pros:**
- Maximum flexibility
- Tailored to each character
- Easy to understand

**Cons:**
- **No Framework**: Arbitrary trait selection, inconsistent across characters
- **Not Validated**: Traits may not be independent or comprehensive
- **Scaling Issues**: Different trait sets per character makes comparison hard
- **Reinventing the Wheel**: Ignores decades of personality research

**Verdict:** ❌ **Rejected** - Why ignore established science? Big Five is already optimized.

### Alternative 4: LLM-Only (No Explicit Personality Model)

**Description:** Just write detailed character descriptions, let LLM figure it out.

**Pros:**
- Simplest implementation
- Flexible, natural language
- No need to quantify personality

**Cons:**
- **Inconsistency**: LLM may interpret descriptions differently each time
- **Not Tunable**: Can't adjust "make him 10% more direct" easily
- **No Evaluation**: Can't measure if personality is consistent
- **Scaling**: Hard to ensure consistency across multiple characters

**Verdict:** ❌ **Rejected** - Too unreliable, can't ensure consistency.

### Alternative 5: Behavior Cloning (Fine-Tuning on Historical Texts)

**Description:** Fine-tune LLM on Marcus's writings to absorb personality implicitly.

**Pros:**
- Learns style directly from source
- No need to model personality explicitly
- Could capture subtleties

**Cons:**
- **Expensive**: Requires model training
- **Limited Data**: Marcus's writings limited (Meditations is ~80K words)
- **Overfitting**: May memorize quotes instead of learning style
- **Not Interpretable**: Can't explain or adjust personality
- **No Generalization**: Doesn't help with modern problems

**Verdict:** ❌ **Rejected for MVP** - See ADR-001, we're using GPT-4 + prompting instead.

---

## Implementation Details

### Personality Profile Structure

```python
# src/core/personality.py

from dataclasses import dataclass
from typing import List

@dataclass
class BigFive:
    """Big Five personality traits (0-1 scale)"""
    openness: float
    conscientiousness: float
    extraversion: float
    agreeableness: float
    neuroticism: float

@dataclass
class HEXACO:
    """HEXACO personality traits (0-1 scale)"""
    honesty_humility: float
    emotionality: float
    extraversion: float
    agreeableness: float
    conscientiousness: float
    openness: float

@dataclass
class VoiceCharacteristics:
    """Communication style (0-1 scale)"""
    formality: float
    wisdom_density: float
    directness: float
    empathy: float
    stoic_detachment: float

@dataclass
class StoicAttributes:
    """Stoic-specific dimensions (0-1 scale)"""
    virtue_focus: float
    acceptance: float
    rationality: float
    cosmopolitanism: float
    memento_mori: float

@dataclass
class PersonalityProfile:
    """Complete personality model"""
    name: str
    big_five: BigFive
    hexaco: HEXACO
    voice: VoiceCharacteristics
    stoic_attributes: StoicAttributes
    response_patterns: List[str]
    
    def generate_system_prompt(self) -> str:
        """Generate LLM system prompt from personality"""
        # ... (see earlier example)
    
    def calculate_temperature(self) -> float:
        """Determine LLM temperature from personality"""
        # Higher wisdom_density → lower temperature (more consistent)
        # Higher openness → higher temperature (more creative)
        base = 0.7
        wisdom_adjustment = -self.voice.wisdom_density * 0.3
        openness_adjustment = (self.big_five.openness - 0.5) * 0.2
        return max(0.3, min(1.0, base + wisdom_adjustment + openness_adjustment))
```

### Loading from YAML

```python
# Load character personality from file
import yaml
from pathlib import Path

def load_character(name: str) -> PersonalityProfile:
    """Load character personality from YAML"""
    file_path = Path(f"characters/{name}.yaml")
    
    with open(file_path) as f:
        data = yaml.safe_load(f)
    
    return PersonalityProfile(
        name=data["name"],
        big_five=BigFive(**data["personality"]["big_five"]),
        hexaco=HEXACO(**data["personality"]["hexaco"]),
        voice=VoiceCharacteristics(**data["personality"]["voice"]),
        stoic_attributes=StoicAttributes(**data["personality"]["stoic_attributes"]),
        response_patterns=data["personality"]["response_patterns"]
    )
```

### Quality Scoring

```python
def score_response_consistency(
    response: str,
    personality: PersonalityProfile
) -> float:
    """Score how well response matches personality (0-1)"""
    
    score = 0.0
    
    # Check formality (linguistic analysis)
    measured_formality = analyze_formality(response)
    formality_match = 1.0 - abs(measured_formality - personality.voice.formality)
    score += formality_match * 0.2
    
    # Check wisdom density (philosophical content ratio)
    wisdom_ratio = count_philosophical_concepts(response) / len(response.split())
    wisdom_match = 1.0 - abs(wisdom_ratio - personality.voice.wisdom_density * 0.15)
    score += wisdom_match * 0.3
    
    # Check Stoic principles present
    stoic_keywords = ["virtue", "control", "nature", "reason", "accept"]
    if any(kw in response.lower() for kw in stoic_keywords):
        score += 0.3
    
    # Check for anachronisms (modern slang)
    if not contains_anachronisms(response):
        score += 0.2
    
    return min(1.0, score)
```

---

## Success Metrics

We will consider this personality framework successful if:

✅ **Consistency**: Responses score ≥0.90 on personality consistency test  
✅ **Authenticity**: 10 philosophy experts rate Marcus 4.5+/5 for authenticity  
✅ **User Satisfaction**: Users report feeling like they're talking to "real Marcus" (>4/5)  
✅ **Scalability**: Successfully create 3 distinct characters with this framework  
✅ **Explainability**: Team can explain why Marcus responds a certain way using personality model  

**Review Date:** After 60 days in production

---

## Future Enhancements

**Phase 2+:**

1. **Dynamic Personality**: Adjust traits based on conversation context (e.g., more empathy for grief)
2. **Character Growth**: Allow personality to evolve over long-term relationships
3. **Personality Comparison**: Show users how Marcus differs from Epictetus, Seneca
4. **User Preferences**: Let users adjust traits ("Make Marcus 20% more direct")
5. **Multi-Character Conversations**: Characters with different personalities interact

---

## References

- [Big Five Personality Traits (Wikipedia)](https://en.wikipedia.org/wiki/Big_Five_personality_traits)
- [HEXACO Model of Personality](https://hexaco.org/)
- [The Big Five Personality Traits (Verywell Mind)](https://www.verywellmind.com/the-big-five-personality-dimensions-2795422)
- [Meditations - Marcus Aurelius](https://en.wikipedia.org/wiki/Meditations) (Primary source)
- Internal: `characters/marcus_aurelius.yaml` (Implementation)
- Internal: `src/core/personality.py` (Code implementation)

---

**Decision Owner:** AI Research Lead  
**Approved By:** Product Owner, Engineering Lead  
**Status:** ✅ **Accepted** and implemented









