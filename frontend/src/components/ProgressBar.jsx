
export default function ProgressBar({ completed, total }) {
  const percentage =
    total > 0 ? Math.round((completed / total) * 100) : 0;

  return (
    <div className="progress-card">
      <div className="progress-heading">
        <h3>Overall Progress</h3>
        <strong>{percentage}%</strong>
      </div>

      <div
        className="progress-track"
        role="progressbar"
        aria-label="Task completion progress"
        aria-valuenow={percentage}
        aria-valuemin={0}
        aria-valuemax={100}
      >
        <div
          className="progress-fill"
          style={{ width: `${percentage}%` }}
        />
      </div>

      <p className="muted">
        {completed} of {total} tasks completed
      </p>
    </div>
  );
}
