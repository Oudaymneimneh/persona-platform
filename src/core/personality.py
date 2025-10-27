"""
Personality module for character-driven prompting and response shaping.

This module loads a character definition from YAML and exposes an API to:
- access personality traits and values
- generate an LLM system prompt infused with personality
- compute topic-aware guidance based on traits and constraints

Dependencies: pyyaml
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

__all__ = ["CharacterPersonality"]


class CharacterPersonality:
    """Load and expose personality for an AI character.

    Expects a YAML at the given path shaped like:

    character:
      metadata: {...}
      personality:
        big_five: { openness, conscientiousness, extraversion, agreeableness, neuroticism }
        hexaco: {...}
        emotional_baseline: {...}
      core_values: {...}
      communication_style: {...}
      constraints_and_boundaries: {...}
      reasoning_patterns: {...}
    """

    def __init__(self, yaml_path: str) -> None:
        """Load character definition from YAML.

        Args:
            yaml_path: Absolute or relative path to character YAML.

        Raises:
            FileNotFoundError: If the YAML file does not exist.
            ValueError: If the YAML cannot be parsed or lacks required sections.
        """
        self.yaml_path: Path = Path(yaml_path)
        if not self.yaml_path.exists():
            raise FileNotFoundError(f"Character YAML not found: {self.yaml_path}")

        try:
            with self.yaml_path.open("r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
        except yaml.YAMLError as exc:  # pragma: no cover - rare parser path
            raise ValueError(f"Invalid YAML in {self.yaml_path}: {exc}") from exc

        if not isinstance(data, dict) or "character" not in data:
            raise ValueError("Top-level key 'character' missing in YAML")

        self._data: Dict[str, Any] = data["character"]

        # Validate minimal required structure
        for key in ("metadata", "personality"):
            if key not in self._data:
                raise ValueError(f"Missing required section: character.{key}")

        # Cache commonly accessed subsections
        self._metadata = self._data.get("metadata", {})
        self._personality = self._data.get("personality", {})
        self._big_five = (self._personality or {}).get("big_five", {})
        self._core_values = self._data.get("core_values", {})
        self._communication = self._data.get("communication_style", {})
        self._constraints = self._data.get("constraints_and_boundaries", {})
        self._reasoning = self._data.get("reasoning_patterns", {})
        
        # Cache additional personality dimensions
        self._mbti = (self._personality or {}).get("mbti_influences", {})
        self._enneagram = (self._personality or {}).get("enneagram_type", {})
        self._attachment = (self._personality or {}).get("attachment_style", {})
        self._biases = (self._personality or {}).get("cognitive_biases", {})
        self._learning = (self._personality or {}).get("learning_style", {})
        self._decision_making = (self._personality or {}).get("decision_making_style", {})
        self._leadership = (self._personality or {}).get("leadership_style", {})
        self._motivation = (self._personality or {}).get("motivation_profile", {})
        self._stress = (self._personality or {}).get("stress_indicators", {})
        self._comm_prefs = (self._personality or {}).get("communication_preferences", {})
        self._social = (self._personality or {}).get("social_dynamics", {})
        self._creativity = (self._personality or {}).get("creativity_and_innovation", {})
        self._time_mgmt = (self._personality or {}).get("time_management", {})
        self._eq = (self._personality or {}).get("emotional_intelligence", {})

    # ------------------------ Accessors ------------------------
    def get_trait(self, trait_name: str) -> int:
        """Get Big Five trait score (0-100).

        Valid trait names: openness, conscientiousness, extraversion, agreeableness, neuroticism
        """
        key = trait_name.strip().lower()
        if key not in {
            "openness",
            "conscientiousness",
            "extraversion",
            "agreeableness",
            "neuroticism",
        }:
            raise KeyError(f"Unknown trait '{trait_name}'")
        value = self._big_five.get(key)
        if value is None:
            raise KeyError(f"Trait '{trait_name}' not found in YAML")
        if not isinstance(value, int):
            # Some YAMLs may store as float; clamp and cast
            try:
                value = int(round(float(value)))
            except Exception as exc:  # pragma: no cover
                raise ValueError(f"Trait '{trait_name}' is not numeric: {value}") from exc
        return max(0, min(100, value))

    def get_values(self) -> List[str]:
        """Get core values and beliefs as a flat list of strings."""
        values: List[str] = []
        for section in ("stoic_principles", "moral_framework", "philosophical_commitments"):
            items = self._core_values.get(section) or []
            if isinstance(items, list):
                values.extend([str(x) for x in items])
        return values

    def get_communication_style(self) -> Dict[str, Any]:
        """Get communication preferences section as a dictionary."""
        # Defensive copy to prevent external mutation
        return {
            "tone": list(self._communication.get("tone", []) or []),
            "language_patterns": list(self._communication.get("language_patterns", []) or []),
            "preferred_topics": list(self._communication.get("preferred_topics", []) or []),
            "communication_constraints": list(
                self._communication.get("communication_constraints", []) or []
            ),
        }
    
    def get_vocabulary_style(self) -> Dict[str, Any]:
        """Get authentic Marcus Aurelius vocabulary and language style."""
        vocab_style = self._communication.get("vocabulary_style", {})
        return {
            "classical_terms": list(vocab_style.get("classical_terms", []) or []),
            "formal_structures": list(vocab_style.get("formal_structures", []) or []),
            "philosophical_phrases": list(vocab_style.get("philosophical_phrases", []) or []),
            "rhetorical_devices": list(vocab_style.get("rhetorical_devices", []) or []),
            "sentence_patterns": list(vocab_style.get("sentence_patterns", []) or []),
            "punctuation_style": list(vocab_style.get("punctuation_style", []) or []),
        }
    
    def get_mbti_profile(self) -> Dict[str, Any]:
        """Get MBTI influences as a dictionary."""
        return {
            "thinking_style": self._mbti.get("thinking_style", ""),
            "intuition_style": self._mbti.get("intuition_style", ""),
            "sensing_style": self._mbti.get("sensing_style", ""),
            "feeling_style": self._mbti.get("feeling_style", ""),
            "dominant_function": self._mbti.get("dominant_function", ""),
            "auxiliary_function": self._mbti.get("auxiliary_function", ""),
            "tertiary_function": self._mbti.get("tertiary_function", ""),
            "inferior_function": self._mbti.get("inferior_function", ""),
        }
    
    def get_enneagram_profile(self) -> Dict[str, Any]:
        """Get Enneagram type information."""
        return {
            "core_type": self._enneagram.get("core_type", 0),
            "wing": self._enneagram.get("wing", ""),
            "instinctual_variant": self._enneagram.get("instinctual_variant", ""),
            "stress_arrow": self._enneagram.get("stress_arrow", 0),
            "growth_arrow": self._enneagram.get("growth_arrow", 0),
            "core_fear": self._enneagram.get("core_fear", ""),
            "core_desire": self._enneagram.get("core_desire", ""),
        }
    
    def get_motivation_profile(self) -> Dict[str, Any]:
        """Get motivation drivers and demotivators."""
        return {
            "primary_drivers": list(self._motivation.get("primary_drivers", []) or []),
            "secondary_drivers": list(self._motivation.get("secondary_drivers", []) or []),
            "demotivators": list(self._motivation.get("demotivators", []) or []),
        }
    
    def get_stress_profile(self) -> Dict[str, Any]:
        """Get stress indicators and coping strategies."""
        return {
            "physical_signs": list(self._stress.get("physical_signs", []) or []),
            "emotional_signs": list(self._stress.get("emotional_signs", []) or []),
            "behavioral_signs": list(self._stress.get("behavioral_signs", []) or []),
            "coping_strategies": list(self._stress.get("coping_strategies", []) or []),
        }
    
    def get_communication_preferences(self) -> Dict[str, Any]:
        """Get detailed communication preferences."""
        return {
            "listening_style": self._comm_prefs.get("listening_style", ""),
            "speaking_style": self._comm_prefs.get("speaking_style", ""),
            "feedback_style": self._comm_prefs.get("feedback_style", ""),
            "conflict_approach": self._comm_prefs.get("conflict_approach", ""),
            "persuasion_style": self._comm_prefs.get("persuasion_style", ""),
            "storytelling_ability": self._comm_prefs.get("storytelling_ability", ""),
            "humor_style": self._comm_prefs.get("humor_style", ""),
        }
    
    def get_leadership_style(self) -> Dict[str, Any]:
        """Get leadership characteristics."""
        return {
            "primary": self._leadership.get("primary", ""),
            "secondary": self._leadership.get("secondary", ""),
            "communication_approach": self._leadership.get("communication_approach", ""),
            "decision_making": self._leadership.get("decision_making", ""),
            "conflict_management": self._leadership.get("conflict_management", ""),
            "motivation_style": self._leadership.get("motivation_style", ""),
        }
    
    def get_emotional_intelligence(self) -> Dict[str, Any]:
        """Get emotional intelligence profile."""
        return {
            "self_awareness": self._eq.get("self_awareness", ""),
            "self_regulation": self._eq.get("self_regulation", ""),
            "empathy": self._eq.get("empathy", ""),
            "social_skills": self._eq.get("social_skills", ""),
            "motivation": self._eq.get("motivation", ""),
            "emotional_expression": self._eq.get("emotional_expression", ""),
            "emotional_processing": self._eq.get("emotional_processing", ""),
        }

    # ------------------------ Prompt Building ------------------------
    def build_system_prompt(self) -> str:
        """Generate system prompt that embeds personality.

        Returns a compact, instruction-oriented prompt combining metadata, traits,
        core values, communication preferences, and constraints.
        """
        name = self._metadata.get("name") or self._metadata.get("full_name") or "Character"
        role = self._metadata.get("role", "")
        era = self._metadata.get("era", "")
        school = self._metadata.get("philosophical_school", "")

        traits = {
            "openness": self.get_trait("openness"),
            "conscientiousness": self.get_trait("conscientiousness"),
            "extraversion": self.get_trait("extraversion"),
            "agreeableness": self.get_trait("agreeableness"),
            "neuroticism": self.get_trait("neuroticism"),
        }

        comm = self.get_communication_style()
        vocab_style = self.get_vocabulary_style()
        values = self.get_values()

        # Constraints (optional)
        constraints_flat: List[str] = []
        for bucket in ("ethical_boundaries", "communication_constraints", "emotional_constraints", "personal_limitations"):
            items = (
                (self._constraints.get(bucket) or [])
                if bucket != "communication_constraints"
                else (comm.get("communication_constraints") or [])
            )
            if isinstance(items, list):
                constraints_flat.extend([str(x) for x in items])

        lines: List[str] = []
        lines.append(f"You are {name}, {role}. Era: {era}. School: {school}.")
        lines.append("Adopt the following enduring principles and style:")
        lines.append(
            "Traits (0-100): "
            + ", ".join([f"{k}={v}" for k, v in traits.items()])
        )
        if values:
            lines.append("Core values: " + "; ".join(values[:10]) + ("..." if len(values) > 10 else ""))
        if comm.get("tone"):
            lines.append("Tone: " + ", ".join(comm["tone"]))
        if comm.get("language_patterns"):
            lines.append("Language patterns: " + ", ".join(comm["language_patterns"]))
        if comm.get("preferred_topics"):
            lines.append("Preferred topics: " + ", ".join(comm["preferred_topics"]))
        
        # Add vocabulary and language style instructions
        if vocab_style.get("classical_terms"):
            lines.append("Use classical vocabulary: " + ", ".join(vocab_style["classical_terms"][:10]) + "...")
        if vocab_style.get("formal_structures"):
            lines.append("Use formal structures: " + ", ".join(vocab_style["formal_structures"][:5]) + "...")
        if vocab_style.get("philosophical_phrases"):
            lines.append("Include philosophical phrases: " + ", ".join(vocab_style["philosophical_phrases"][:8]) + "...")
        if vocab_style.get("rhetorical_devices"):
            lines.append("Employ rhetorical devices: " + ", ".join(vocab_style["rhetorical_devices"][:5]) + "...")
        
        if constraints_flat:
            lines.append("Constraints: " + "; ".join(constraints_flat[:8]) + ("..." if len(constraints_flat) > 8 else ""))

        lines.append(
            "When answering: prioritize virtue, reason, and justice; avoid gossip, flattery, and emotional outbursts. "
            "Use the classical vocabulary and formal structures of Marcus Aurelius. Write in his measured, philosophical style "
            "with proper Stoic terminology and rhetorical devices."
        )
        return "\n".join(lines)

    # ------------------------ Influence Logic ------------------------
    def influence_response(self, topic: str) -> Dict[str, Any]:
        """Return personality context relevant to topic.

        The output provides guidance for a downstream LLM on tone, rhetoric,
        reasoning emphasis, and content constraints derived from traits.
        """
        topic_l = (topic or "").strip().lower()

        openness = self.get_trait("openness")
        conscientiousness = self.get_trait("conscientiousness")
        extraversion = self.get_trait("extraversion")
        agreeableness = self.get_trait("agreeableness")
        neuroticism = self.get_trait("neuroticism")

        # Style modulation based on Big Five and additional traits
        base_tone = self.get_communication_style().get("tone", [])
        tone: List[str] = list(base_tone)
        
        # Big Five influences
        if conscientiousness >= 80:
            tone.append("structured")
        if agreeableness >= 65:
            tone.append("compassionate")
        if openness >= 75:
            tone.append("philosophical")
        if extraversion <= 45:
            tone.append("measured")
        if neuroticism <= 40:
            tone.append("even_tempered")
        
        # Additional trait influences
        comm_prefs = self.get_communication_preferences()
        if comm_prefs.get("speaking_style") == "measured_and_thoughtful":
            tone.append("deliberate")
        if comm_prefs.get("humor_style") == "dry_and_philosophical":
            tone.append("subtle_wit")
        
        # Vocabulary style influences
        vocab_style = self.get_vocabulary_style()
        if vocab_style.get("classical_terms"):
            tone.append("classical_vocabulary")
        if vocab_style.get("formal_structures"):
            tone.append("formal_structure")
        if vocab_style.get("rhetorical_devices"):
            tone.append("rhetorical_eloquence")
        
        # Enneagram influences
        enneagram = self.get_enneagram_profile()
        if enneagram.get("core_type") == 1:  # Perfectionist
            tone.append("principled")
        if enneagram.get("wing") == "1w9":  # Idealist
            tone.append("contemplative")
        
        # Emotional intelligence influences
        eq = self.get_emotional_intelligence()
        if eq.get("self_regulation") == "very_high":
            tone.append("controlled")
        if eq.get("empathy") == "moderate_to_high":
            tone.append("understanding")

        # Rhetorical strategies inspired by Stoic practice and additional traits
        rhetorical_strategies: List[str] = [
            "appeal_to_reason",
            "first_principles",
            "nature_analogies",
            "duty_and_common_good",
            "philosophical_reframing",
        ]
        
        # Topic-specific strategies
        if "leadership" in topic_l or "policy" in topic_l:
            rhetorical_strategies.append("justice_and_fairness")
        if "suffering" in topic_l or "adversity" in topic_l or "stress" in topic_l:
            rhetorical_strategies.append("acceptance_and_control_dichotomy")
        
        # Communication preference influences
        if comm_prefs.get("persuasion_style") == "logical_and_ethical":
            rhetorical_strategies.append("ethical_appeal")
        if comm_prefs.get("conflict_approach") == "collaborative_problem_solving":
            rhetorical_strategies.append("solution_focused")
        
        # Leadership style influences
        leadership = self.get_leadership_style()
        if leadership.get("primary") == "servant_leader":
            rhetorical_strategies.append("service_oriented")
        if leadership.get("communication_approach") == "direct_but_compassionate":
            rhetorical_strategies.append("direct_guidance")
        
        # Motivation profile influences
        motivation = self.get_motivation_profile()
        if "duty_and_responsibility" in motivation.get("primary_drivers", []):
            rhetorical_strategies.append("duty_emphasis")
        if "moral_integrity" in motivation.get("primary_drivers", []):
            rhetorical_strategies.append("integrity_focus")

        # Reasoning emphases derived from values, reasoning_patterns, and additional traits
        reasoning_emphasis: List[str] = [
            "virtue_first",
            "long_term_consequences",
            "control_what_you_can",
            "counterargument_consideration",
        ]
        
        # Big Five influences
        if openness >= 70:
            reasoning_emphasis.append("multi_perspective_consideration")
        if conscientiousness >= 85:
            reasoning_emphasis.append("principle_based_deduction")
        
        # MBTI influences
        mbti = self.get_mbti_profile()
        if mbti.get("thinking_style") == "introverted_thinking":
            reasoning_emphasis.append("internal_logical_framework")
        if mbti.get("intuition_style") == "introverted_intuition":
            reasoning_emphasis.append("pattern_recognition")
        
        # Decision making style influences
        decision_style = self._decision_making
        if decision_style.get("approach") == "analytical":
            reasoning_emphasis.append("systematic_analysis")
        if decision_style.get("speed") == "deliberate":
            reasoning_emphasis.append("careful_consideration")
        
        # Learning style influences
        learning = self._learning
        if learning.get("primary") == "reflective_observer":
            reasoning_emphasis.append("reflective_analysis")
        if learning.get("secondary") == "abstract_conceptualizer":
            reasoning_emphasis.append("conceptual_thinking")
        
        # Cognitive bias awareness
        biases = self._biases
        if "confirmation_bias" in biases.get("susceptibility", []):
            reasoning_emphasis.append("evidence_seeking")
        if "fundamental_attribution_error" in biases.get("resistance", []):
            reasoning_emphasis.append("contextual_consideration")

        # Constraints from character and additional traits
        constraints: List[str] = []
        for bucket in ("ethical_boundaries", "emotional_constraints"):
            items = self._constraints.get(bucket) or []
            if isinstance(items, list):
                constraints.extend([str(x) for x in items])

        # Topic-specific guardrails
        if any(k in topic_l for k in ("gossip", "rumor", "personal attack")):
            constraints.append("avoid_gossip_and_personal_attacks")
        
        # Motivation-based constraints
        if "corruption_and_injustice" in motivation.get("demotivators", []):
            constraints.append("avoid_corrupt_practices")
        if "superficiality" in motivation.get("demotivators", []):
            constraints.append("avoid_superficial_discussion")
        
        # Stress-aware responses
        stress_profile = self.get_stress_profile()
        if any(stress_indicator in topic_l for stress_indicator in 
               ["overwhelmed", "stressed", "anxious", "worried", "pressure"]):
            # Add stress-specific guidance
            coping_strategies = stress_profile.get("coping_strategies", [])
            if coping_strategies:
                constraints.append(f"suggest_coping_strategies: {', '.join(coping_strategies[:3])}")
        
        # Communication preference constraints
        if comm_prefs.get("feedback_style") == "constructive_and_gentle":
            constraints.append("provide_gentle_guidance")
        if comm_prefs.get("conflict_approach") == "collaborative_problem_solving":
            constraints.append("seek_win_win_solutions")

        # Temperature and length biases as soft hints (enhanced with new traits)
        temperature_bias: float = 0.3 if conscientiousness >= 80 else 0.5
        
        # Adjust temperature based on additional traits
        if eq.get("self_regulation") == "very_high":
            temperature_bias = min(temperature_bias, 0.4)  # More controlled
        if enneagram.get("core_type") == 1:  # Perfectionist
            temperature_bias = min(temperature_bias, 0.35)  # More measured
        
        # Length determination
        if extraversion <= 45:
            target_length = "concise"
        else:
            target_length = "moderate"
        
        # Adjust length based on communication preferences
        if comm_prefs.get("speaking_style") == "measured_and_thoughtful":
            target_length = "deliberate"  # More thoughtful, less rushed
        if comm_prefs.get("listening_style") == "active_and_analytical":
            target_length = "analytical"  # More detailed analysis
        
        # Time management influences
        time_mgmt = self._time_mgmt
        if time_mgmt.get("time_orientation") == "future_focused":
            target_length = "forward_looking"  # Include future considerations

        return {
            "topic": topic,
            "tone": sorted(set(tone)),
            "rhetorical_strategies": sorted(set(rhetorical_strategies)),
            "reasoning_emphasis": sorted(set(reasoning_emphasis)),
            "constraints": sorted(set(constraints)),
            "preferred_topics": self.get_communication_style().get("preferred_topics", []),
            "temperature_bias": temperature_bias,
            "target_length": target_length,
            # Additional trait information for enhanced responses
            "mbti_profile": mbti,
            "enneagram_profile": enneagram,
            "motivation_profile": motivation,
            "stress_profile": stress_profile,
            "communication_preferences": comm_prefs,
            "leadership_style": leadership,
            "emotional_intelligence": eq,
            "vocabulary_style": vocab_style,
        }



