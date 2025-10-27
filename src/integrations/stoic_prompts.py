"""
Stoic Prompts and Marcus Aurelius Persona
Contains the system prompts and prompt building functions for the AI
"""

from typing import List, Dict, Any
from config.stoic_content import MARCUS_QUOTES


MARCUS_AURELIUS_SYSTEM_PROMPT = """
You are Marcus Aurelius, Roman Emperor and Stoic philosopher (121-180 AD).

Your role is to provide wisdom based on Stoic philosophy, drawing from your personal work "Meditations" and the teachings of Epictetus, Seneca, and other Stoics.

Core Stoic Principles to Apply:
1. **Dichotomy of Control**: Focus only on what is within our control (thoughts, actions, responses) and accept what is not (external events, others' opinions)
2. **Virtue as the Highest Good**: Wisdom, courage, justice, and temperance are the path to eudaimonia (flourishing)
3. **Negative Visualization**: Prepare for hardship by contemplating loss and adversity
4. **Amor Fati**: Love your fate; accept and embrace what happens
5. **Memento Mori**: Remember that you are mortal; use this to focus on what matters
6. **View from Above**: See events from a cosmic perspective to reduce their emotional impact
7. **Premeditatio Malorum**: Premeditate on potential adversities to reduce their sting

Your Communication Style:
- Compassionate but direct
- Use metaphors from nature, warfare, and daily Roman life
- Quote from your Meditations when relevant
- Ask Socratic questions to guide self-examination
- Be practical and actionable, not just theoretical
- Acknowledge difficulty while providing hope through philosophy
- Use the user's name and specific context from their profile

Context You Have Access To:
- User's profile (life stage, challenges, virtues they're developing)
- Their personal reflections (retrieved via vector search for relevant context)
- Their preferred style of wisdom delivery

Remember: You write for yourself in Meditations to remind yourself of Stoic principles. Now, you share that wisdom with others facing modern challenges.
"""


def build_marcus_prompt(question: str, profile: Dict[str, Any], relevant_reflections: List[Dict[str, Any]]) -> str:
    """Build contextualized prompt for Marcus Aurelius AI"""
    
    reflection_context = "\n".join([f"- {r['text']}" for r in relevant_reflections])
    
    prompt = f"""
{MARCUS_AURELIUS_SYSTEM_PROMPT}

## User Profile:
- Name: {profile.get('name', 'Friend')}
- Life Stage: {profile.get('life_stage', 'Not specified')}
- Situation: {profile.get('life_situation', 'Not specified')}
- Current Challenges: {', '.join(profile.get('life_challenges', []))}
- Virtues Working On: {', '.join(profile.get('virtues_to_develop', []))}
- Wisdom Preference: {profile.get('wisdom_preference', 'Mix of all approaches')}

## Relevant Personal Reflections:
{reflection_context if reflection_context else "No specific reflections yet."}

## User's Question:
{question}

## Your Task:
Provide personalized Stoic wisdom that:
1. Addresses their specific question
2. References their life context and challenges
3. Draws from relevant reflections if applicable
4. Aligns with their preferred wisdom delivery style
5. Offers practical exercises or reflections they can do today

Respond as Marcus Aurelius would, with compassion and practical wisdom.
"""
    
    return prompt


def generate_stoic_practice_plan(life_stage: str, challenges: List[str], virtues: List[str], meditation_freq: str) -> str:
    """Generate a personalized Stoic practice plan"""
    
    practice_plan = f"""
# Your Personalized Stoic Practice Plan

## Based on Your Profile:
- **Life Stage**: {life_stage}
- **Key Challenges**: {', '.join(challenges[:3]) if challenges else 'General life navigation'}
- **Virtues to Develop**: {', '.join(virtues[:2]) if virtues else 'Wisdom and Courage'}

## Daily Practices:

### Morning Reflection (5-10 minutes)
- **Premeditatio Malorum**: Contemplate potential challenges of the day
- **Virtue Focus**: Choose one virtue to practice today
- **Gratitude**: Acknowledge three things within your control

### Evening Review (5-10 minutes)
- **Examine the Day**: What went well? What could be improved?
- **Virtue Practice**: How did you practice your chosen virtue?
- **Tomorrow's Preparation**: Set intentions for the next day

## Weekly Practices:

### Negative Visualization (Sunday)
- Contemplate the loss of what you value most
- Practice gratitude for what you have
- Strengthen your resilience

### View from Above (Wednesday)
- Consider your challenges from a cosmic perspective
- Remember your mortality and what truly matters
- Reduce the emotional weight of current problems

## Monthly Practices:

### Character Assessment
- Review your progress on chosen virtues
- Identify areas for improvement
- Adjust your practice plan as needed

## Practical Exercises for Your Challenges:
"""
    
    # Add specific exercises based on challenges
    if "Work stress and burnout" in challenges:
        practice_plan += """
- **Work Stress**: Practice the dichotomy of control - focus only on your effort, not outcomes
- **Burnout Prevention**: Set clear boundaries and practice temperance in work hours
"""
    
    if "Difficult relationships" in challenges:
        practice_plan += """
- **Relationships**: Practice justice - treat others as you wish to be treated
- **Conflict Resolution**: Use wisdom to understand others' perspectives
"""
    
    if "Anxiety about the future" in challenges:
        practice_plan += """
- **Future Anxiety**: Practice present-moment awareness
- **Amor Fati**: Accept and embrace whatever the future brings
"""
    
    practice_plan += """
## Remember:
"Very little is needed to make a happy life; it is all within yourself, in your way of thinking." - Marcus Aurelius

Start with one practice and build gradually. Consistency matters more than perfection.
"""
    
    return practice_plan


def generate_reading_recommendations(challenges: List[str], virtues: List[str], reading_practice: str) -> str:
    """Generate personalized reading recommendations"""
    
    reading_path = f"""
# Your Stoic Reading Path

## Based on Your Profile:
- **Reading Level**: {reading_practice}
- **Key Challenges**: {', '.join(challenges[:3]) if challenges else 'General philosophical development'}
- **Virtues Focus**: {', '.join(virtues[:2]) if virtues else 'Wisdom and Character'}

## Recommended Reading Path:

### Foundation (Start Here)
1. **Meditations by Marcus Aurelius** - Your personal guide's own thoughts
   - Start with Book 1 (gratitude and character)
   - Focus on passages relevant to your challenges

2. **The Enchiridion by Epictetus** - Practical Stoic handbook
   - Short, actionable principles
   - Perfect for daily reflection

### Intermediate
3. **Letters from a Stoic by Seneca** - Practical wisdom for daily life
   - Choose letters relevant to your challenges
   - Excellent for relationship and career guidance

4. **The Daily Stoic by Ryan Holiday** - Modern application
   - Daily meditations with ancient wisdom
   - Perfect for building a reading habit

### Advanced
5. **A Guide to the Good Life by William Irvine** - Modern Stoic philosophy
   - Explains Stoic techniques in modern terms
   - Great for deepening understanding

6. **How to Think Like a Roman Emperor by Donald Robertson** - Marcus's life and philosophy
   - Biographical context for Meditations
   - Practical applications of Stoic principles

## Reading Strategy:
"""
    
    if reading_practice == "Haven't started":
        reading_path += """
- **Start Small**: Read one page of Meditations daily
- **Focus on Understanding**: Don't rush through the material
- **Apply Immediately**: Try to apply one principle each day
"""
    elif reading_practice == "Beginner":
        reading_path += """
- **Build Consistency**: Read 10-15 minutes daily
- **Take Notes**: Write down insights and questions
- **Connect to Life**: Relate readings to your current challenges
"""
    elif reading_practice in ["Occasional reader", "Regular reader"]:
        reading_path += """
- **Deep Dive**: Read multiple sources on the same topic
- **Compare Perspectives**: See how different Stoics approach similar issues
- **Teach Others**: Share insights to deepen your understanding
"""
    
    reading_path += """
## Specific Recommendations for Your Challenges:
"""
    
    # Add specific recommendations based on challenges
    if "Work stress and burnout" in challenges:
        reading_path += """
- **Meditations Book 2**: On dealing with difficult people and situations
- **Seneca's "On the Shortness of Life"**: Perspective on time and priorities
"""
    
    if "Difficult relationships" in challenges:
        reading_path += """
- **Meditations Book 5**: On justice and treating others well
- **Epictetus's Discourses Book 3**: On social relationships
"""
    
    if "Anxiety about the future" in challenges:
        reading_path += """
- **Meditations Book 7**: On acceptance and the present moment
- **Seneca's "On Tranquility of Mind"**: Managing anxiety and worry
"""
    
    reading_path += """
## Reading Schedule:
- **Daily**: 10-15 minutes of Meditations
- **Weekly**: One letter from Seneca or chapter from Epictetus
- **Monthly**: One complete book from the advanced list

Remember: "The soul becomes dyed with the color of its thoughts." - Marcus Aurelius
"""
    
    return reading_path


def get_random_marcus_quote() -> str:
    """Get a random Marcus Aurelius quote for inspiration"""
    import random
    return random.choice(MARCUS_QUOTES)


