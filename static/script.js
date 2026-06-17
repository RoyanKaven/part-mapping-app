// =========================
// ✅ 클립보드
// =========================
function copy(text){
    if(!text) return;

    navigator.clipboard.writeText(text)
        .then(()=>console.log("복사됨"))
        .catch(()=>console.log("복사 실패"));
}


// =========================
// ✅ 테이블 출력
// =========================
function renderTable(data){

    document.getElementById("resultBody").innerHTML = `
        <tr>
            <td>${data.ls || ""}</td>
            <td>${data.cnh || ""}</td>
            <td>${data.spring || ""}</td>
            <td>${data.plain || ""}</td>
            <td>${data.desc || ""}</td>
        </tr>
    `;
}


// =========================
// ✅ LS 검색
// =========================
async function searchLS(){

    const val = document.getElementById("ls_input").value.trim();

    if(!val){
        alert("LS Part No 입력하세요");
        return;
    }

    try{
        const res = await fetch("/api/search_ls",{
            method:"POST",
            headers:{"Content-Type":"application/json"},
            body:JSON.stringify({part_no:val})
        });

        const data = await res.json();

        document.getElementById("cnh_input").value = data.cnh || "";

        renderTable(data);

        copy(data.cnh);

    }catch(err){
        console.error(err);
        alert("서버 오류");
    }
}


// =========================
// ✅ CNH 검색
// =========================
async function searchCNH(){

    const val = document.getElementById("cnh_input").value.trim();

    if(!val){
        alert("CNH Part No 입력하세요");
        return;
    }

    try{
        const res = await fetch("/api/search_cnh",{
            method:"POST",
            headers:{"Content-Type":"application/json"},
            body:JSON.stringify({part_no:val})
        });

        const data = await res.json();

        document.getElementById("ls_input").value = data.ls || "";

        renderTable(data);

        copy(data.ls);

    }catch(err){
        console.error(err);
        alert("서버 오류");
    }
}


// =========================
// ✅ Enter 키
// =========================
document.addEventListener("DOMContentLoaded", ()=>{

    document.getElementById("ls_input").addEventListener("keypress", e=>{
        if(e.key==="Enter") searchLS();
    });

    document.getElementById("cnh_input").addEventListener("keypress", e=>{
        if(e.key==="Enter") searchCNH();
    });

});