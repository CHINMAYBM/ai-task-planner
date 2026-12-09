
import { useState, useEffect } from "react";
import {
  BrainCircuit,
  ListTodo,
  Clock,
  CheckCircle2,
  AlertCircle,
  Sparkles,
  RotateCcw,
} from "lucide-react";

import {
  loadSavedPlan,
  savePlan,
} from "./services/storage";

import GoalForm from "./components/GoalForm";
import TaskCard from "./components/TaskCard";
import ProgressBar from "./components/ProgressBar";
import { generateTaskPlan } from "./services/api";

import "./App.css";

export default function App() {
  const [savedData] = useState(loadSavedPlan);

const [goal, setGoal] = useState(
  savedData?.goal || ""
);

const [plan, setPlan] = useState(
  savedData?.plan || null
);

const [loading, setLoading] = useState(false);

const [error, setError] = useState("");

const [completedTasks, setCompletedTasks] = useState(
  savedData?.completedTasks || []
);

const [completedSubtasks, setCompletedSubtasks] = useState(
  savedData?.completedSubtasks || []
);

useEffect(() => {
  savePlan({
    goal,
    plan,
    completedTasks,
    completedSubtasks,
  });
}, [goal, plan, completedTasks, completedSubtasks]);

  async function handleSubmit(event) {
    event.preventDefault();

    const cleanGoal = goal.trim();

if (
  cleanGoal.length < 10 ||
  cleanGoal.split(/\s+/).length < 3
) {
  setError(
    "Please enter a clear goal with at least 3 words and 10 characters."
  );
  return;
}

    setLoading(true);
    setError("");

    try {
      const data = await generateTaskPlan(goal.trim());

      setPlan(data);
      setCompletedTasks([]);
      setCompletedSubtasks([]);
    } catch (err) {
      setError(
        err instanceof TypeError
          ? "Unable to connect to the backend server."
          : err.message
      );
    } finally {
      setLoading(false);
    }
  }

  function toggleTask(id) {
    const task = plan.tasks.find((item) => item.id === id);
    const isCompleted = completedTasks.includes(id);

    const keys = task.subtasks.map(
      (_, index) => `${id}-${index}`
    );

    setCompletedTasks((previous) =>
      isCompleted
        ? previous.filter((item) => item !== id)
        : [...previous, id]
    );

    setCompletedSubtasks((previous) =>
      isCompleted
        ? previous.filter((item) => !keys.includes(item))
        : [...new Set([...previous, ...keys])]
    );
  }

  function toggleSubtask(taskId, index) {
    const key = `${taskId}-${index}`;

    const updated = completedSubtasks.includes(key)
      ? completedSubtasks.filter((item) => item !== key)
      : [...completedSubtasks, key];

    setCompletedSubtasks(updated);

    const task = plan.tasks.find((item) => item.id === taskId);

    const allCompleted = task.subtasks.every(
      (_, i) => updated.includes(`${taskId}-${i}`)
    );

    setCompletedTasks((previous) =>
      allCompleted
        ? [...new Set([...previous, taskId])]
        : previous.filter((id) => id !== taskId)
    );
  }

  function resetPlan() {
    setGoal("");
    setPlan(null);
    setError("");
    setCompletedTasks([]);
    setCompletedSubtasks([]);
  }

  const totalHours = plan
    ? plan.tasks.reduce(
        (sum, task) => sum + task.estimated_hours,
        0
      )
    : 0;

  return (
    <div className="app">
      <header className="navbar">
        <div className="brand">
          <div className="brand-icon">
            <BrainCircuit size={28} />
          </div>

          <div>
            <h1>AI Task Planner</h1>
            <p>Powered by Gemini AI</p>
          </div>
        </div>

        <span className="ai-label">
          <Sparkles size={16} />
          AI Powered
        </span>
      </header>

      <main className="container">
        <section className="hero">
          <span className="eyebrow">PLAN SMARTER. ACHIEVE MORE.</span>

          <h2>Turn your goals into reality.</h2>

          <p>
            Break down complex goals into clear, actionable
            tasks with the power of artificial intelligence.
          </p>
        </section>

        <GoalForm
          goal={goal}
          setGoal={setGoal}
          onSubmit={handleSubmit}
          loading={loading}
        />

        {error && (
          <div className="error-message" role="alert">
            <AlertCircle size={22} />
            <span>{error}</span>
          </div>
        )}

        {loading && (
          <div className="loading-message" role="status">
            <Sparkles size={30} />
            <h3>Creating your personalized plan...</h3>
            <p>
              AI is analyzing your goal and organizing tasks.
            </p>
          </div>
        )}

        {plan && !loading && (
          <section className="results">
            <div className="results-heading">
              <div>
                <span className="eyebrow">YOUR ACTION PLAN</span>
                <h2>{plan.goal}</h2>
              </div>

              <button
                className="secondary-button"
                onClick={resetPlan}
              >
                <RotateCcw size={17} />
                Reset
              </button>
            </div>

            <div className="stats-grid">
              <div className="stat-card">
                <ListTodo size={24} />
                <strong>{plan.tasks.length}</strong>
                <span>Total Tasks</span>
              </div>

              <div className="stat-card">
                <Clock size={24} />
                <strong>{Number(totalHours.toFixed(2))}h</strong>
                <span>Estimated Effort</span>
              </div>

              <div className="stat-card">
                <CheckCircle2 size={24} />
                <strong>{completedTasks.length}</strong>
                <span>Completed Tasks</span>
              </div>
            </div>

            <ProgressBar
              completed={completedTasks.length}
              total={plan.tasks.length}
            />

            <div className="task-list">
              {plan.tasks.map((task) => (
                <TaskCard
                  key={task.id}
                  task={task}
                  tasks={plan.tasks}
                  completed={completedTasks.includes(task.id)}
                  completedSubtasks={completedSubtasks}
                  onToggle={toggleTask}
                  onToggleSubtask={toggleSubtask}
                />
              ))}
            </div>
          </section>
        )}

        {!plan && !loading && (
          <div className="empty-state">
            <ListTodo size={42} />
            <h3>Your task plan will appear here</h3>
            <p>Enter a goal above to get started.</p>
          </div>
        )}
      </main>

      <footer>
        AI Task Planner · React + FastAPI + Gemini AI
      </footer>
    </div>
  );
}
