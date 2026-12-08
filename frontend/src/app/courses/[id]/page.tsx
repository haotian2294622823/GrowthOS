"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

interface Lesson {
  id: number;
  title: string;
  position: number;
  video_url: string;
}

interface CourseDetail {
  id: number;
  title: string;
  lessons: Lesson[];
  completed_lessons: number;
  total_lessons: number;
}

export default function CourseDetailPage() {
  const { id } = useParams();
  const [course, setCourse] = useState<CourseDetail | null>(null);

  useEffect(() => {
    fetch(`http://127.0.0.1:8000/api/courses/${id}`)
      .then((res) => res.json())
      .then((data) => setCourse(data));
  }, [id]);

  if (!course) {
    return <main>加载中...</main>;
  }

  return (
    <main>
      <p>
        <Link href="/">← 返回课程列表</Link>
      </p>
      <h1>{course.title}</h1>
      <p>
        {course.total_lessons === 0
          ? "暂无课时"
          : `已完成 ${course.completed_lessons} / ${course.total_lessons} 节`}
      </p>

      {course.lessons.map((lesson) => (
        <section key={lesson.id} style={{ marginTop: 24 }}>
          <h3>
            第 {lesson.position} 节：{lesson.title}
          </h3>
          <video controls src={`http://127.0.0.1:8000${lesson.video_url}`} />
        </section>
      ))}
    </main>
  );
}
