 let count = 0;                                                                                                                                                        
                                                                                                                                                                        
  function addQuestion() {                                                                                                                                              
      count++;                                                                                                                                                          
      const container = document.getElementById("questions-container");
      const div = document.createElement("div");                                                                                                                        
      div.className = "border rounded p-3 mb-3";
      div.innerHTML = `
          <h6>Вопрос ${count}</h6>                                                                                                                                      
          <div class="mb-2">                  
              <label>Категория</label>                                                                                                                                  
              <input type="text" name="q_category_${count}" class="form-control" required>
          </div>                                                                                                                                                        
          <div class="mb-2">              
              <label>Вопрос</label>                                                                                                                                     
              <input type="text" name="q_question_${count}" class="form-control" required>                                                                              
          </div>                                                                                                                                                        
          <div class="mb-2">                                                                                                                                            
              <label>Правильный ответ</label>
              <input type="text" name="q_answer_${count}" class="form-control" required>                                                                                
          </div>                              
          <div class="mb-2">                                                                                                                                            
              <label>Цена</label>
              <input type="number" name="q_reward_${count}" class="form-control" value="100" required>                                                                  
          </div>                              
          <button type="button" class="btn btn-danger btn-sm" onclick="this.parentElement.remove()">                                                                    
              Удалить                         
          </button>                                                                                                                                                     
      `;
      container.appendChild(div);                                                                                                                                       
  }               
                                                                                                                                                                        
  const isPublic = document.getElementById("id_is_public");
  const passwordField = document.getElementById("id_password").closest("p");
                                              
  function togglePassword() {                                                                                                                                           
      passwordField.style.display = isPublic.checked ? "none" : "block";
  }                                                                                                                                                                     
                                          
  isPublic.addEventListener("change", togglePassword);                                                                                                                  
  togglePassword();                                                                                                                                                     
     