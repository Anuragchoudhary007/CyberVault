function copyPwd(id) {
  const pwdField = document.getElementById(id);
  pwdField.type = "text";
  pwdField.select();
  document.execCommand("copy");
  pwdField.type = "password";
  alert("Password copied!");
}

function generatePwd() {
  const charset = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()";
  let pwd = "";
  for (let i = 0; i < 12; i++) pwd += charset.charAt(Math.floor(Math.random() * charset.length));
  document.getElementById("pwd").value = pwd;
}
