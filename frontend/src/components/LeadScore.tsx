interface LeadScoreProps {
  score: number;
  size?: 'sm' | 'md' | 'lg';
}

export default function LeadScore({ score, size = 'md' }: LeadScoreProps) {
  const getScoreColor = (score: number) => {
    if (score >= 70) return 'bg-green-100 text-green-800 border-green-300';
    if (score >= 50) return 'bg-yellow-100 text-yellow-800 border-yellow-300';
    return 'bg-red-100 text-red-800 border-red-300';
  };

  const getSizeClasses = () => {
    switch (size) {
      case 'sm':
        return 'text-xs px-2 py-1';
      case 'lg':
        return 'text-lg px-4 py-2';
      default:
        return 'text-sm px-3 py-1.5';
    }
  };

  return (
    <span
      className={`inline-flex items-center font-semibold rounded-full border ${getScoreColor(score)} ${getSizeClasses()}`}
    >
      {score}/100
    </span>
  );
}
