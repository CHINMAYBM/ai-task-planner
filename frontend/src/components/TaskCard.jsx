
import { useState } from "react";
import {
  Clock,
  ChevronDown,
  ChevronUp,
  Link2,
  Layers,
} from "lucide-react";

export default function TaskCard({
  task,
  completed,
  onToggle,
  completedSubtasks,
  onToggleSubtask,
  tasks,
}) {
  const [expanded, setExpanded] = useState(true);

  const dependencyNames = task.dependencies.map(
    (id) => tasks.find((item) => item.id === id)?.title || `Task ${id}`
  );

  return (
    <article className={`task-card ${completed ? "completed" : ""}`}>
      <div className="task-header">
        <input
          type="checkbox"
          checked={completed}
          onChange={() => onToggle(task.id)}
          aria-label={`Complete ${task.title}`}
        />

        <div className="task-title">
          <h3>
            {task.id}. {task.title}
          </h3>
          <p>{task.description}</p>
        </div>

        <button
          type="button"
          className="icon-button"
          onClick={() => setExpanded(!expanded)}
          aria-label="Toggle subtasks"
          aria-expanded={expanded}
        >
          {expanded ? <ChevronUp /> : <ChevronDown />}
        </button>
      </div>

      <div className="task-meta">
        <span className={`priority ${task.priority.toLowerCase()}`}>
          {task.priority} Priority
        </span>

        <span className="tag">{task.difficulty}</span>

        <span className="tag">
          <Clock size={15} />
          {task.estimated_hours} hours
        </span>

        <span className="tag">
          <Layers size={15} />
          {task.subtasks.length} subtasks
        </span>
      </div>

      {expanded && (
        <div className="subtasks">
          <h4>Actionable Subtasks</h4>

          {task.subtasks.map((subtask, index) => {
            const key = `${task.id}-${index}`;
            const checked = completedSubtasks.includes(key);

            return (
              <label
                className={`subtask ${checked ? "checked" : ""}`}
                key={key}
              >
                <input
                  type="checkbox"
                  checked={checked}
                  onChange={() => onToggleSubtask(task.id, index)}
                />
                <span>{subtask}</span>
              </label>
            );
          })}
        </div>
      )}

      <div className="dependencies">
        <Link2 size={16} />

        {dependencyNames.length > 0
          ? `Depends on: ${dependencyNames.join(", ")}`
          : "No dependencies"}
      </div>
    </article>
  );
}
