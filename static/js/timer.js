// 간단한 카운트다운 (테스트용: 25분 대신 10초로 바꿔서 테스트 가능)
let totalSeconds = 25 * 60; // 실제: 25분
let interval = null;

function formatTime(s) {
  let m = Math.floor(s / 60);
  let sec = s % 60;
  return `${String(m).padStart(2,'0')}:${String(sec).padStart(2,'0')}`;
}

document.addEventListener("DOMContentLoaded", () => {
  const display = document.getElementById("timerDisplay");
  const startBtn = document.getElementById("startBtn");
  const stopBtn = document.getElementById("stopBtn");

  display.innerText = formatTime(totalSeconds);

  startBtn.addEventListener("click", () => {
    if (interval) return;
    interval = setInterval(() => {
      totalSeconds--;
      display.innerText = formatTime(totalSeconds);
      if (totalSeconds <= 0) {
        clearInterval(interval);
        interval = null;
        alert("타이머 종료! 편지를 작성하세요.");
        // 편지 페이지로 이동(로그인 필요)
        window.location.href = "/letters";
      }
    }, 1000);
  });

  stopBtn.addEventListener("click", () => {
    if (interval) {
      clearInterval(interval);
      interval = null;
    }
  });
});