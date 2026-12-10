type MentorImageRecord = {
  id: string
  imageUrl?: string | null
}

const imageModules = import.meta.glob<string>(
  '../assets/prof_images/*.{png,webp,jpg,jpeg}',
  {
    eager: true,
    query: '?url',
    import: 'default',
  },
)

export const localMentorImageUrls = Object.fromEntries(
  Object.entries(imageModules).map(([path, url]) => {
    const fileName = path.split('/').pop() ?? ''
    const mentorId = fileName.replace(/\.(png|webp|jpe?g)$/i, '')
    return [mentorId, url]
  }),
) as Readonly<Record<string, string>>

export function getLocalMentorImageUrl(mentorId: string): string | undefined {
  return localMentorImageUrls[mentorId]
}

export function withLocalMentorImage<T extends MentorImageRecord>(mentor: T): T {
  const localImageUrl = getLocalMentorImageUrl(mentor.id)
  if (!localImageUrl || mentor.imageUrl) return mentor
  return { ...mentor, imageUrl: localImageUrl }
}
