type StatCardProps = {
  title: string;
  value: number;
  description: string;
};

export default function StatCard({
  title,
  value,
  description,
}: StatCardProps) {
  return (
    <div>
      <h3>{title}</h3>
      <p>{value}</p>
      <p>{description}</p>
    </div>
  );
}