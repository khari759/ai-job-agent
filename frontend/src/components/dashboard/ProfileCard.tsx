
type ProfileCardProps = {
  experience: string
  skills: string[]
  location: string
  onEdit: () => void
}

function ProfileCard({
  experience,
  skills,
  location,
  onEdit,
}: ProfileCardProps) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <h3 className="font-bold">Your profile</h3>

      <p className="mt-1 text-xs text-slate-500">
        Candidate information
      </p>

      <div className="mt-5 space-y-4">
        <div>
          <p className="text-xs text-slate-400">Experience</p>
          <p className="mt-1 text-sm font-semibold">{experience}</p>
        </div>

        <div>
          <p className="text-xs text-slate-400">Primary skills</p>
          <p className="mt-1 text-sm font-semibold">
            {skills.join(', ')}
          </p>
        </div>

        <div>
          <p className="text-xs text-slate-400">
            Preferred location
          </p>
          <p className="mt-1 text-sm font-semibold">{location}</p>
        </div>
      </div>

      <button
        onClick={onEdit}
        className="mt-5 w-full rounded-lg border border-slate-200 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50"
      >
        Edit preferences
      </button>
    </div>
  )
}

export default ProfileCard
