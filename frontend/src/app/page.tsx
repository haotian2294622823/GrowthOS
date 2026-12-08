"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

interface Course {
  id: number;
  title: string;
}

export default function HomePage() {
  const [courses, setCourses] = useState<Course[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/api/courses")
      .then((res) => res.json())
      .then((data) => setCourses(data))
      .catch((err) => console.error("获取课程失败:", err))
      .finally(() => setLoading(false));
  }, []);

  return (
    <main>
      <h1>我的课程</h1>

      {loading ? (
        <p>加载中...</p>
      ) : (
        <div className="course-grid">
          {courses.map((course) => (
            <Link
              key={course.id}
              href={`/courses/${course.id}`}
              className="course-card"
            >
              <div className="course-tag">COURSE #{course.id}</div>
              <div className="course-title">{course.title}</div>
              <div className="course-action">进入学习 →</div>
            </Link>
          ))}
        </div>
      )}
    </main>
  );
}