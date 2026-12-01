
import Image from "next/image";
import Link from "next/link";

import {
  Baby,
  Heart,
  Hospital,
  UsersRound,
} from "lucide-react";

const agents = [
  {
    id: "baby",
    name: "Baby Care",
    description: "신생아 성장·건강",
    icon: Baby,
    color: "#398DBD"
  },
  {
    id: "mom",
    name: "Mom Care",
    description: "산모 신체·정서",
    icon: Heart,
    color: "#E47E67"
  },
  {
    id: "medical",
    name: "Medical Care",
    description: "의료기관·상담",
    icon: Hospital,
    color: "#689F85"
  },
  {
    id: "family",
    name: "Family Care",
    description: "가족 돌봄·협업",
    icon: UsersRound,
    color: "#A58570"
  },
];

export default function Home() {
  return (
    <main className="flex min-h-dvh justify-center text-[#4B4039] ">

      <div className="w-full max-w-md min-[720px]:px-6 px-3 g-[#F9F3EB] min-[720px]:border min-[720px]:border-black/10">

        {/* BebeMomo Logo */}
        <div className="mt-5 min-[720px]:mb-17 mb-10 flex flex-col items-center">
          <Image
            src="/logo.png"
            alt="BebeMomo"
            width={280}
            height={280}
            priority
            className="min-[720px]:w-[260px] object-contain"
          />

          <p className="text-center text-sm font-medium text-[#806B5C]">
            신생아와 산모를 위한 AI Care Agent
          </p>

        </div>

        {/* Agent Selection */}
        <div className="grid grid-cols-2 gap-3">

          {agents.map((agent) => {
            const Icon = agent.icon;

            return (
              <Link
                key={agent.id}
                href={`/chat?agent=${agent.id}`}
                className="group flex min-h-[130px] flex-col items-center justify-center gap-2 rounded-2xl border border-black/10 px-3 py-5 transition-all duration-200 hover:-translate-y-1 hover:shadow-md active:scale-95"
              >

                <Icon
                  size={30}
                  strokeWidth={1.7}
                  style={{ color: agent.color }}
                />

                <h2 className="mt-1 text-[0.9rem] font-semibold">
                  {agent.name}
                </h2>

                <p className="text-xs text-[#806B5C]">
                  {agent.description}
                </p>

              </Link>
            );
          })}

        </div>

        {/* Footer */}
        <footer className="min-[720px]:mt-20 mt-18 text-center text-[11px] tracking-wide text-[#A58570]">
          @BebeMomo · AI Care Agent
        </footer>

      </div>

    </main>
  );
}
