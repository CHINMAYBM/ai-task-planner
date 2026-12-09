
import { Sparkles, LoaderCircle } from "lucide-react";

export default function GoalForm({
  goal,
  setGoal,
  onSubmit,
  loading,
}) {
  return (
    <form className="goal-form" onSubmit={onSubmit}>
      <h2>What do you want to achieve?</h2>

      <p className="muted">
        Describe your goal and let AI create an actionable plan.
      </p>

      <textarea
        value={goal}
        onChange={(e) => setGoal(e.target.value)}
        placeholder="Example: Build an e-commerce website using React and FastAPI..."
        maxLength={2000}
        rows={5}
        disabled={loading}
        required
      />

      <div className="example-goals">
  <p className="muted">Try an example:</p>

  {[
    "Build an e-commerce website",
    "Prepare for a software developer interview",
    "Develop a warehouse management system",
    "Launch a small online business",
  ].map((example) => (
    <button
      key={example}
      type="button"
      className="example-button"
      disabled={loading}
      onClick={() => setGoal(example)}
    >
      {example}
    </button>
  ))}
</div>

      <div className="form-footer">
        <span className="muted">
          {goal.length}/2000 characters
        </span>

        <button
          className="primary-button"
          type="submit"
          disabled={loading || goal.trim().length < 10}
        >
          {loading ? (
            <>
              <LoaderCircle className="spinner" size={20} />
              Generating Plan...
            </>
          ) : (
            <>
              <Sparkles size={20} />
              Generate Task Plan
            </>
          )}
        </button>
      </div>
    </form>
  );
}
