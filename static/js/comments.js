// static/js/comments.js
// Handles like button clicks & (optional) AJAX comment submission
document.addEventListener('DOMContentLoaded', function () {
  // Likes handled inline in template too; this is optional extra
  // If you want AJAX comment posting, uncomment and adapt the block below.

  /* Example AJAX comment submit (optional):
  const commentForm = document.getElementById('commentForm');
  if(commentForm){
    commentForm.addEventListener('submit', function(e){
      e.preventDefault();
      const formData = new FormData(commentForm);
      fetch(commentForm.action, {
        method: 'POST',
        body: formData
      }).then(r => r.text()).then(html => {
        // naive approach: reload page to see new comment
        location.reload();
      }).catch(console.error);
    });
  }
  */
});
