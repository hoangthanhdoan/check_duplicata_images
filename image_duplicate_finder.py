import os
import time
import imagehash
from PIL import Image
from collections import defaultdict
from typing import List, Dict, Set, Tuple


class ImageDuplicateFinder:
    def __init__(self, directory_path: str):
        self.directory_path = directory_path
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif'}
    
    def get_image_files(self) -> List[str]:
        """Lấy danh sách các file ảnh hợp lệ trong thư mục"""
        image_files = []
        
        for root, dirs, files in os.walk(self.directory_path):
            for file in files:
                file_path = os.path.join(root, file)
                file_ext = os.path.splitext(file)[1].lower()
                
                if file_ext in self.supported_formats:
                    image_files.append(file_path)
        
        return image_files
    
    def calculate_image_hash(self, image_path: str) -> str:
        """Tính hash cho một ảnh sử dụng perceptual hashing"""
        try:
            with Image.open(image_path) as img:
                # Chuyển về RGB nếu cần
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                # Tính perceptual hash
                return str(imagehash.phash(img))
        except Exception as e:
            print(f"Lỗi khi xử lý file {image_path}: {e}")
            return None
    
    def find_duplicates(self) -> Dict[str, List[str]]:
        """Tìm các ảnh duplicate dựa trên hash"""
        image_files = self.get_image_files()
        hash_groups = defaultdict(list)
        
        print(f"Đang xử lý {len(image_files)} file ảnh...")
        
        for image_path in image_files:
            image_hash = self.calculate_image_hash(image_path)
            if image_hash:
                hash_groups[image_hash].append(image_path)
        
        # Chỉ giữ lại các nhóm có nhiều hơn 1 file (duplicate)
        duplicates = {hash_val: files for hash_val, files in hash_groups.items() 
                     if len(files) > 1}
        
        return duplicates
    
    def print_duplicates(self, duplicates: Dict[str, List[str]]):
        """In kết quả duplicate ra console"""
        if not duplicates:
            print("Không tìm thấy ảnh duplicate nào!")
            return
        
        print(f"\nTìm thấy {len(duplicates)} nhóm ảnh duplicate:")
        print("=" * 60)
        
        for i, (hash_val, files) in enumerate(duplicates.items(), 1):
            print(f"\nNhóm {i} (Hash: {hash_val[:8]}...):")
            for j, file_path in enumerate(files, 1):
                file_size = os.path.getsize(file_path)
                file_size_mb = file_size / (1024 * 1024)
                print(f"  {j}. {file_path} ({file_size_mb:.2f} MB)")
        
        total_duplicates = sum(len(files) - 1 for files in duplicates.values())
        print(f"\nTổng cộng: {total_duplicates} file ảnh duplicate")
    
    def save_duplicates_to_file(self, duplicates: Dict[str, List[str]], output_file: str):
        """Lưu kết quả duplicate ra file text"""
        if not duplicates:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write("Không tìm thấy ảnh duplicate nào!\n")
            return
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"KẾT QUẢ TÌM DUPLICATE IMAGES\n")
            f.write(f"Thư mục: {self.directory_path}\n")
            f.write(f"Thời gian: {os.popen('date').read().strip()}\n")
            f.write("=" * 80 + "\n\n")
            
            f.write(f"Tìm thấy {len(duplicates)} nhóm ảnh duplicate:\n")
            f.write("=" * 60 + "\n")
            
            for i, (hash_val, files) in enumerate(duplicates.items(), 1):
                f.write(f"\nNhóm {i} (Hash: {hash_val[:8]}...):\n")
                for j, file_path in enumerate(files, 1):
                    file_size = os.path.getsize(file_path)
                    file_size_mb = file_size / (1024 * 1024)
                    f.write(f"  {j}. {file_path} ({file_size_mb:.2f} MB)\n")
            
            total_duplicates = sum(len(files) - 1 for files in duplicates.values())
            f.write(f"\nTổng cộng: {total_duplicates} file ảnh duplicate\n")
            
            # Thêm thống kê chi tiết
            f.write(f"\nTHỐNG KÊ CHI TIẾT:\n")
            f.write("-" * 40 + "\n")
            f.write(f"Số nhóm duplicate: {len(duplicates)}\n")
            f.write(f"Số file duplicate: {total_duplicates}\n")
            f.write(f"Tổng dung lượng có thể tiết kiệm: {self._calculate_savings(duplicates):.2f} MB\n")
    
    def _calculate_savings(self, duplicates: Dict[str, List[str]]) -> float:
        """Tính dung lượng có thể tiết kiệm nếu xóa duplicate"""
        total_savings = 0
        for files in duplicates.values():
            # Giữ lại 1 file, xóa các file còn lại
            for file_path in files[1:]:  # Bỏ qua file đầu tiên
                total_savings += os.path.getsize(file_path) / (1024 * 1024)
        return total_savings
    
    def get_duplicate_files_to_delete(self, duplicates: Dict[str, List[str]]) -> List[str]:
        """Lấy danh sách các file duplicate sẽ bị xóa (giữ lại file đầu tiên)"""
        files_to_delete = []
        for files in duplicates.values():
            # Giữ lại file đầu tiên, xóa các file còn lại
            files_to_delete.extend(files[1:])
        return files_to_delete
    
    def preview_deletion(self, duplicates: Dict[str, List[str]]) -> Dict:
        """Xem trước thông tin xóa duplicate"""
        files_to_delete = self.get_duplicate_files_to_delete(duplicates)
        total_size = sum(os.path.getsize(f) for f in files_to_delete)
        total_size_mb = total_size / (1024 * 1024)
        
        return {
            'files_to_delete': files_to_delete,
            'total_files': len(files_to_delete),
            'total_size_mb': total_size_mb,
            'groups_affected': len(duplicates)
        }
    
    def delete_duplicates(self, duplicates: Dict[str, List[str]], dry_run: bool = False) -> Dict:
        """Xóa các file duplicate (luôn giữ file đầu tiên)"""
        if not duplicates:
            return {'deleted': 0, 'errors': [], 'saved_mb': 0}
        
        files_to_delete = self.get_duplicate_files_to_delete(duplicates)
        deleted_count = 0
        errors = []
        total_saved = 0
        
        # Tạo backup log
        backup_file = f"deletion_backup_{int(time.time())}.txt"
        with open(backup_file, 'w', encoding='utf-8') as f:
            f.write(f"Backup created at: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total files to delete: {len(files_to_delete)}\n")
            f.write("=" * 50 + "\n")
            for file_path in files_to_delete:
                f.write(f"{file_path}\n")
        
        if dry_run:
            print(f"DRY RUN - Sẽ xóa {len(files_to_delete)} files")
            return {'deleted': 0, 'errors': [], 'saved_mb': 0, 'backup_file': backup_file}
        
        print(f"Bắt đầu xóa {len(files_to_delete)} files duplicate...")
        
        for file_path in files_to_delete:
            try:
                if os.path.exists(file_path):
                    file_size = os.path.getsize(file_path)
                    os.remove(file_path)
                    deleted_count += 1
                    total_saved += file_size / (1024 * 1024)
                    print(f"✓ Đã xóa: {file_path}")
                else:
                    errors.append(f"File không tồn tại: {file_path}")
            except Exception as e:
                errors.append(f"Lỗi xóa {file_path}: {str(e)}")
        
        return {
            'deleted': deleted_count,
            'errors': errors,
            'saved_mb': total_saved,
            'backup_file': backup_file
        } 