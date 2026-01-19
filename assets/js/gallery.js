// PhotoSwipe handler for photo-grid galleries
(function() {
  var grids = document.querySelectorAll('.photo-grid');
  grids.forEach(function(grid) {
    grid.querySelectorAll('.photo-thumb').forEach(function(fig) {
      var img = fig.querySelector('img');
      var link = fig.querySelector('a');
      if (img && link && img.dataset.full) {
        link.addEventListener('click', function(e) {
          e.preventDefault();
          var items = [];
          var startIndex = 0;
          grid.querySelectorAll('.photo-thumb').forEach(function(f, idx) {
            var i = f.querySelector('img');
            if (i && i.dataset.full) {
              items.push({
                src: i.dataset.full,
                w: parseInt(i.getAttribute('width')),
                h: parseInt(i.getAttribute('height')),
                msrc: i.src,
                title: i.alt
              });
              if (f === fig) startIndex = idx;
            }
          });
          var pswpEl = document.querySelector('.pswp');
          if (pswpEl && window.PhotoSwipe && window.PhotoSwipeUI_Default) {
            var ps = new PhotoSwipe(pswpEl, PhotoSwipeUI_Default, items, {index: startIndex});
            ps.init();
          }
        });
      }
    });
  });
})();
