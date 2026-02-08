"""
A7DO Enhanced Dashboard with Auto-Stepping
Enables continuous growth and learning with real-time monitoring
"""

import streamlit as st
import time
import importlib.util
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import json

# --------------------------------------------------
# PROJECT ROOT
# --------------------------------------------------
ROOT = Path(__file__).resolve().parent / "A7DO_PROJECT_LIFE-main"

def load_module(name: str, relative_path: str):
    path = ROOT / relative_path
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

# --------------------------------------------------
# LOAD WORLD
# --------------------------------------------------
world_time_mod = load_module("world_time", "09_WORLD_MODEL/time.py")
world_state_mod = load_module("world_state", "09_WORLD_MODEL/world_state.py")

WorldTime = world_time_mod.WorldTime
WorldState = world_state_mod.WorldState

# --------------------------------------------------
# LOAD LIFE LOOP
# --------------------------------------------------
life_loop_mod = load_module("life_loop", "00_CORE_EXISTENCE/bootstrap/life_loop.py")
LifeLoop = life_loop_mod.LifeLoop

# --------------------------------------------------
# SESSION STATE INITIALIZATION
# --------------------------------------------------
def init_session_state():
    """Initialize all session state variables"""
    if "life" not in st.session_state:
        world_time = WorldTime()
        world_state = WorldState()
        st.session_state.life = LifeLoop(world_time, world_state)
    
    if "auto_run" not in st.session_state:
        st.session_state.auto_run = False
    
    if "run_speed" not in st.session_state:
        st.session_state.run_speed = 0.1  # seconds per tick
    
    if "history" not in st.session_state:
        st.session_state.history = {
            "tick": [],
            "energy": [],
            "strain": [],
            "internal_time": [],
            "world_time": [],
            "memory_count": [],
            "pulse_alive": []
        }
    
    if "learning_metrics" not in st.session_state:
        st.session_state.learning_metrics = {
            "total_experiences": 0,
            "unique_actions": set(),
            "avg_energy": 0,
            "max_energy": 0,
            "min_energy": float('inf'),
            "patterns_discovered": 0,
            "successful_cycles": 0,
            "learning_rate": 1.0
        }
    
    if "behavioral_patterns" not in st.session_state:
        st.session_state.behavioral_patterns = {
            "energy_levels": [],
            "strain_levels": [],
            "action_frequency": {},
            "optimal_energy_range": [5.0, 8.0]
        }
    
    if "achievements" not in st.session_state:
        st.session_state.achievements = []

# Initialize session state
init_session_state()

life = st.session_state.life

# --------------------------------------------------
# DASHBOARD LAYOUT
# --------------------------------------------------
st.set_page_config(
    page_title="A7DO Growth Dashboard",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 A7DO Enhanced Growth Dashboard")
st.markdown("Real-time monitoring of A7DO's growth, learning, and development")

# --------------------------------------------------
# SIDEBAR CONTROLS
# --------------------------------------------------
st.sidebar.title("⚙️ Control Panel")

# Auto-run controls
st.sidebar.subheader("🤖 Auto-Stepping")
auto_run = st.sidebar.checkbox("Enable Auto-Run", value=st.session_state.auto_run)
st.session_state.auto_run = auto_run

if auto_run:
    speed = st.sidebar.slider(
        "Speed (ticks/sec)",
        min_value=1,
        max_value=50,
        value=10,
        key="speed_slider"
    )
    st.session_state.run_speed = 1.0 / speed

# Manual controls
st.sidebar.subheader("🎮 Manual Control")
col1, col2 = st.sidebar.columns(2)
with col1:
    if st.button("▶️ Tick"):
        life.tick()
        update_history()

with col2:
    if st.sidebar.button("⏸️ Pause"):
        st.session_state.auto_run = False

# Reset button
if st.sidebar.button("🔄 Reset System"):
    world_time = WorldTime()
    world_state = WorldState()
    st.session_state.life = LifeLoop(world_time, world_state)
    st.session_state.history = {
        "tick": [],
        "energy": [],
        "strain": [],
        "internal_time": [],
        "world_time": [],
        "memory_count": [],
        "pulse_alive": []
    }
    st.session_state.learning_metrics = {
        "total_experiences": 0,
        "unique_actions": set(),
        "avg_energy": 0,
        "max_energy": 0,
        "min_energy": float('inf')
    }
    st.rerun()

# --------------------------------------------------
# AUTO-RUN LOGIC
# --------------------------------------------------
def update_history():
    """Update historical data after each tick"""
    current_tick = len(st.session_state.history["tick"])
    
    st.session_state.history["tick"].append(current_tick)
    st.session_state.history["energy"].append(life.energy.level())
    st.session_state.history["strain"].append(life.overload.strain)
    st.session_state.history["internal_time"].append(life.internal_time)
    st.session_state.history["world_time"].append(life.world_time.t)
    st.session_state.history["memory_count"].append(len(life.memory._events))
    st.session_state.history["pulse_alive"].append(life.pulse.is_alive())
    
    # Update learning metrics
    st.session_state.learning_metrics["total_experiences"] += 1
    
    last_action = getattr(life.motor, "last_action", None)
    if last_action:
        st.session_state.learning_metrics["unique_actions"].add(last_action)
        
        # Track action frequency
        if last_action not in st.session_state.behavioral_patterns["action_frequency"]:
            st.session_state.behavioral_patterns["action_frequency"][last_action] = 0
        st.session_state.behavioral_patterns["action_frequency"][last_action] += 1
    
    current_energy = life.energy.level()
    current_strain = life.overload.strain
    
    # Track energy and strain patterns
    st.session_state.behavioral_patterns["energy_levels"].append(current_energy)
    st.session_state.behavioral_patterns["strain_levels"].append(current_strain)
    
    # Keep only recent patterns (last 100 ticks)
    if len(st.session_state.behavioral_patterns["energy_levels"]) > 100:
        st.session_state.behavioral_patterns["energy_levels"].pop(0)
        st.session_state.behavioral_patterns["strain_levels"].pop(0)
    
    # Update energy statistics
    if current_energy > st.session_state.learning_metrics["max_energy"]:
        st.session_state.learning_metrics["max_energy"] = current_energy
    if current_energy < st.session_state.learning_metrics["min_energy"]:
        st.session_state.learning_metrics["min_energy"] = current_energy
    
    total_ticks = len(st.session_state.history["energy"])
    avg_energy = sum(st.session_state.history["energy"]) / total_ticks
    st.session_state.learning_metrics["avg_energy"] = avg_energy
    
    # Detect learning patterns
    detect_patterns_and_achievements(current_energy, current_strain, current_tick)

def detect_patterns_and_achievements(energy, strain, tick):
    """Detect behavioral patterns and award achievements"""
    patterns = st.session_state.behavioral_patterns
    metrics = st.session_state.learning_metrics
    achievements = st.session_state.achievements
    
    # Check for energy stability patterns
    if len(patterns["energy_levels"]) >= 20:
        recent_energy = patterns["energy_levels"][-20:]
        energy_variance = sum((x - sum(recent_energy)/len(recent_energy))**2 for x in recent_energy) / len(recent_energy)
        
        if energy_variance < 0.5 and "energy_stability" not in achievements:
            achievements.append("energy_stability")
            st.toast("🏆 Achievement Unlocked: Energy Stability!", icon="🌟")
    
    # Check for successful recovery cycles
    if energy > 6.0 and strain < 0.3:
        metrics["successful_cycles"] += 1
        if metrics["successful_cycles"] >= 10 and "recovery_master" not in achievements:
            achievements.append("recovery_master")
            st.toast("🏆 Achievement Unlocked: Recovery Master!", icon="💪")
    
    # Check for diverse behavior
    if len(metrics["unique_actions"]) >= 3 and "behavioral_diversity" not in achievements:
        achievements.append("behavioral_diversity")
        st.toast("🏆 Achievement Unlocked: Behavioral Diversity!", icon="🎯")
    
    # Check for memory efficiency
    if len(life.memory._events) >= 50 and tick >= 100 and "memory_efficiency" not in achievements:
        achievements.append("memory_efficiency")
        st.toast("🏆 Achievement Unlocked: Memory Efficiency!", icon="🧠")
    
    # Update learning rate based on recent performance
    if tick > 10:
        recent_performance = sum(patterns["energy_levels"][-10:]) / 10
        target_energy = 7.0
        if recent_performance > target_energy:
            metrics["learning_rate"] = min(1.5, metrics["learning_rate"] + 0.01)
        else:
            metrics["learning_rate"] = max(0.5, metrics["learning_rate"] - 0.01)

# Execute auto-run
if st.session_state.auto_run:
    life.tick()
    update_history()
    time.sleep(st.session_state.run_speed)
    st.rerun()

# --------------------------------------------------
# MAIN DASHBOARD DISPLAY
# --------------------------------------------------
# Current State
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("🔋 Energy Level", f"{life.energy.level():.2f}", 
              delta=f"{life.energy.level() - (st.session_state.history['energy'][-1] if st.session_state.history['energy'] else 0):.2f}")

with col2:
    st.metric("😰 Strain Level", f"{life.overload.strain:.3f}",
              delta=f"{life.overload.strain - (st.session_state.history['strain'][-1] if st.session_state.history['strain'] else 0):.3f}")

with col3:
    st.metric("🧠 Memory Events", f"{len(life.memory._events)}",
              delta=f"+{len(life.memory._events) - (st.session_state.history['memory_count'][-1] if st.session_state.history['memory_count'] else 0)}")

with col4:
    st.metric("⏱️ Internal Time", f"{life.internal_time}",
              delta="1" if st.session_state.auto_run else "0")

# Growth Charts
col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 Growth Over Time")
    if len(st.session_state.history["tick"]) > 1:
        df = pd.DataFrame(st.session_state.history)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df['tick'],
            y=df['energy'],
            mode='lines',
            name='Energy',
            line=dict(color='green')
        ))
        fig.add_trace(go.Scatter(
            x=df['tick'],
            y=[s * 10 for s in df['strain']],  # Scale strain for visibility
            mode='lines',
            name='Strain (x10)',
            line=dict(color='red')
        ))
        
        fig.update_layout(
            title="A7DO Growth Metrics",
            xaxis_title="Tick",
            yaxis_title="Value",
            hovermode='x unified',
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("🎯 Learning Progress")
    metrics = st.session_state.learning_metrics
    
    progress_cols = st.columns(2)
    with progress_cols[0]:
        st.metric("Total Experiences", metrics["total_experiences"])
        st.metric("Unique Actions", len(metrics["unique_actions"]))
    
    with progress_cols[1]:
        st.metric("Avg Energy", f"{metrics['avg_energy']:.2f}")
        st.metric("Energy Range", 
                 f"{metrics['min_energy']:.2f} - {metrics['max_energy']:.2f}")
    
    # Learning milestones and achievements
    st.markdown("### 🏆 Learning Milestones")
    milestone_cols = st.columns(3)

    with milestone_cols[0]:
        experience_level = "Beginner" if metrics["total_experiences"] < 50 else "Learner" if metrics["total_experiences"] < 100 else "Experienced" if metrics["total_experiences"] < 500 else "Advanced"
        st.metric("Experience Level", experience_level)
        
    with milestone_cols[1]:
        st.metric("Achievements", len(st.session_state.achievements))
        
    with milestone_cols[2]:
        st.metric("Learning Rate", f"{metrics['learning_rate']:.2f}x")

    progress_exp = min(1.0, metrics["total_experiences"] / 500)
    st.progress(progress_exp, text=f"Experience Progress: {metrics['total_experiences']}/500")

    # Display achievements
    if st.session_state.achievements:
        st.markdown("### 🌟 Achievements Unlocked")
        achievement_mapping = {
            "energy_stability": "⚡ Energy Stability - Maintained consistent energy levels",
            "recovery_master": "💪 Recovery Master - 10+ successful recovery cycles",
            "behavioral_diversity": "🎯 Behavioral Diversity - 3+ unique actions discovered",
            "memory_efficiency": "🧠 Memory Efficiency - Optimal memory usage"
        }
        
        for achievement in st.session_state.achievements:
            if achievement in achievement_mapping:
                st.success(achievement_mapping[achievement])

# Behavioral Analysis
st.subheader("🔬 Behavioral Pattern Analysis")

if len(st.session_state.behavioral_patterns["energy_levels"]) >= 10:
    analysis_cols = st.columns(2)
    
    with analysis_cols[0]:
        st.markdown("### 📊 Energy Pattern Analysis")
        recent_energy = st.session_state.behavioral_patterns["energy_levels"][-20:]
        avg_energy = sum(recent_energy) / len(recent_energy)
        energy_trend = "📈 Rising" if recent_energy[-1] > recent_energy[0] else "📉 Declining" if recent_energy[-1] < recent_energy[0] else "➡️ Stable"
        
        st.metric("Average Energy (20 ticks)", f"{avg_energy:.2f}")
        st.metric("Energy Trend", energy_trend)
        
        # Energy stability indicator
        energy_variance = sum((x - avg_energy)**2 for x in recent_energy) / len(recent_energy)
        stability = "Very Stable" if energy_variance < 0.3 else "Stable" if energy_variance < 1.0 else "Unstable"
        st.metric("Stability", stability)
    
    with analysis_cols[1]:
        st.markdown("### 🎯 Action Patterns")
        action_freq = st.session_state.behavioral_patterns["action_frequency"]
        
        if action_freq:
            most_common = max(action_freq.items(), key=lambda x: x[1])
            st.metric("Most Frequent Action", f"{most_common[0]} ({most_common[1]} times)")
            
            total_actions = sum(action_freq.values())
            diversity_index = len(action_freq) / max(1, total_actions) * 10
            st.metric("Behavior Diversity", f"{diversity_index:.2f}")
        else:
            st.info("No actions recorded yet")

# Memory Analysis
col1, col2 = st.columns(2)

with col1:
    st.subheader("💾 Recent Memory")
    recent_memories = life.memory.recent(5)
    if recent_memories:
        for i, mem in enumerate(recent_memories, 1):
            with st.expander(f"Memory #{len(st.session_state.history['memory_count']) - 5 + i}"):
                st.json(mem["event"])
    else:
        st.info("No memories recorded yet")

with col2:
    st.subheader("🌍 World State")
    world_snapshot = life.world.snapshot()
    st.json(world_snapshot)

# System Health
st.subheader("🏥 System Health")
health_cols = st.columns(3)

with health_cols[0]:
    pulse_status = "✅ Alive" if life.pulse.is_alive() else "❌ Dead"
    st.metric("Pulse Status", pulse_status)

with health_cols[1]:
    energy_status = "🟢 Good" if life.energy.level() > 5 else "🟡 Low" if life.energy.level() > 2 else "🔴 Critical"
    st.metric("Energy Status", energy_status)

with health_cols[2]:
    strain_status = "🟢 Normal" if life.overload.strain < 0.3 else "🟡 Elevated" if life.overload.strain < 0.7 else "🔴 High"
    st.metric("Strain Status", strain_status)

# Development Stage & Learning Insights
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Development Stage")
    development_ticks = life.internal_time
    metrics = st.session_state.learning_metrics
    
    # Calculate composite development score
    experience_score = min(100, metrics["total_experiences"] / 5)
    memory_score = min(100, len(life.memory._events))
    diversity_score = min(100, len(metrics["unique_actions"]) * 20)
    achievement_score = min(100, len(st.session_state.achievements) * 25)
    
    development_score = (experience_score + memory_score + diversity_score + achievement_score) / 4
    
    if development_ticks < 10:
        stage = "🌱 Embryonic"
        stage_desc = "System initializing..."
    elif development_ticks < 50:
        stage = "👶 Infant"
        stage_desc = "Basic functioning..."
    elif development_ticks < 100:
        stage = "🧒 Toddler"
        stage_desc = "Learning interactions..."
    elif development_ticks < 200:
        stage = "👦 Child"
        stage_desc = "Developing patterns..."
    elif development_ticks < 500:
        stage = "🧑 Adolescent"
        stage_desc = "Complex behaviors..."
    else:
        stage = "🧑‍💼 Adult"
        stage_desc = "Mature system"
    
    st.metric("Development Stage", stage)
    st.info(stage_desc)
    st.progress(development_score / 100, text=f"Overall Development: {development_score:.1f}%")

with col2:
    st.subheader("💡 Learning Insights")
    
    # Generate insights based on current state
    insights = []
    
    current_energy = life.energy.level()
    if current_energy < 3.0:
        insights.append("⚠️ Low energy detected - recovery needed")
    elif current_energy > 8.0:
        insights.append("✨ High energy levels - optimal for learning")
    
    if life.overload.strain > 0.5:
        insights.append("🚨 High strain - consider reducing activity")
    
    if len(life.memory._events) >= 50:
        insights.append("🧠 Rich memory formation - good retention")
    
    if len(metrics["unique_actions"]) >= 3:
        insights.append("🎯 Behavioral diversity increasing")
    
    if development_score > 50:
        insights.append("📈 Strong development trajectory")
    
    if insights:
        for insight in insights:
            st.info(insight)
    else:
        st.info("Collecting data for insights...")

# Footer
st.markdown("---")
st.markdown(f"**A7DO Enhanced Dashboard** | Auto-Run: {'🟢 Active' if st.session_state.auto_run else '🔴 Paused'} | Speed: {1/st.session_state.run_speed:.0f} ticks/sec")